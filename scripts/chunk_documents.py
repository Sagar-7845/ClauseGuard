import json
import os
import re
import hashlib
from pathlib import Path
from typing import List, Dict, Tuple
import tiktoken
import pandas as pd
from tqdm import tqdm

# Initialize tokenizer (cl100k_base works with GPT-4, Llama, most modern LLMs)
try:
    tokenizer = tiktoken.get_encoding("cl100k_base")
except:
    print("⚠️ tiktoken not available, using approximate word-based counting")
    tokenizer = None

def count_tokens(text: str) -> int:
    """Count tokens in text using tiktoken or approximate with words."""
    if tokenizer:
        return len(tokenizer.encode(text))
    else:
        # Approximate: 1 token ≈ 0.75 words
        return int(len(text.split()) * 1.33)

def clean_text(text: str) -> str:
    """Clean and normalize text for better processing."""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters but keep punctuation
    text = re.sub(r'[^\w\s\.\,\;\:\?\!\-\(\)\[\]\"\']', '', text)
    # Remove multiple consecutive punctuation
    text = re.sub(r'([\.!?]){2,}', r'\1', text)
    # Normalize quotes
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace(''', "'").replace(''', "'")
    return text.strip()

def detect_headings(text: str) -> List[Tuple[int, str, str]]:
    """
    Detect section headings in privacy policies.
    Returns: List of (char_position, heading_text, heading_type)
    """
    headings = []
    
    # Privacy policy specific heading patterns
    patterns = [
        # Numbered sections: "1. Introduction", "2.1 Data Collection"
        (r'^(\d+\.(?:\d+\.?)*)\s+([A-Z][^\n]{3,80}?)(?:\n|$)', 'numbered'),
        # ALL CAPS headings: "DATA COLLECTION", "INFORMATION WE COLLECT"
        (r'^([A-Z][A-Z\s]{5,80}?)(?:\n|$)', 'caps'),
        # Title Case headings at line start
        (r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,8})(?:\n|$)', 'title'),
        # Common privacy policy sections
        (r'((?:What|How|When|Why|Where)\s+[Ww]e\s+[A-Za-z\s]{5,50}?)(?:\n|$)', 'question'),
    ]
    
    lines = text.split('\n')
    char_pos = 0
    
    for line in lines:
        line_stripped = line.strip()
        if len(line_stripped) < 5:  # Skip very short lines
            char_pos += len(line) + 1
            continue
            
        for pattern, htype in patterns:
            match = re.match(pattern, line_stripped, re.MULTILINE)
            if match:
                heading_text = match.group(0).strip()
                # Filter out common false positives
                if not re.search(r'(https?://|@|\.com|\.pdf)', heading_text, re.I):
                    headings.append((char_pos, heading_text, htype))
                break
        
        char_pos += len(line) + 1
    
    return headings

def split_into_sections(text: str, headings: List[Tuple[int, str, str]]) -> List[Dict]:
    """Split document into sections based on detected headings."""
    sections = []
    
    if not headings:
        # No headings found - treat entire doc as one section
        return [{'heading': 'Full Document', 'text': text, 'start_char': 0}]
    
    for i, (pos, heading, htype) in enumerate(headings):
        start = pos
        # End is the start of next heading or end of document
        end = headings[i + 1][0] if i + 1 < len(headings) else len(text)
        section_text = text[start:end].strip()
        
        sections.append({
            'heading': heading,
            'heading_type': htype,
            'text': section_text,
            'start_char': start,
            'end_char': end
        })
    
    return sections

def chunk_text_with_overlap(text: str, max_tokens: int = 800, overlap_tokens: int = 200) -> List[Dict]:
    """
    Split text into overlapping chunks based on token count.
    Preserves sentence boundaries when possible.
    """
    # Split into sentences (simple approach)
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = []
    current_tokens = 0
    
    for sentence in sentences:
        sentence_tokens = count_tokens(sentence)
        
        if current_tokens + sentence_tokens > max_tokens and current_chunk:
            # Save current chunk
            chunk_text = ' '.join(current_chunk)
            chunks.append({
                'text': chunk_text,
                'token_count': current_tokens
            })
            
            # Start new chunk with overlap
            overlap_size = 0
            overlap_chunk = []
            for s in reversed(current_chunk):
                s_tokens = count_tokens(s)
                if overlap_size + s_tokens <= overlap_tokens:
                    overlap_chunk.insert(0, s)
                    overlap_size += s_tokens
                else:
                    break
            
            current_chunk = overlap_chunk
            current_tokens = overlap_size
        
        current_chunk.append(sentence)
        current_tokens += sentence_tokens
    
    # Add final chunk
    if current_chunk:
        chunk_text = ' '.join(current_chunk)
        chunks.append({
            'text': chunk_text,
            'token_count': current_tokens
        })
    
    return chunks

def generate_doc_hash(content: str) -> str:
    """Generate SHA256 hash for document identity."""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]

def extract_company_name(filename: str) -> str:
    """Extract company name from filename."""
    # Remove extensions and common suffixes
    name = filename.replace('.json', '').replace('_privacy_policy', '').replace('-privacy-policy', '')
    name = re.sub(r'[-_]', ' ', name)
    return name.title()

def process_document(json_path: str, max_tokens: int = 800, overlap_tokens: int = 200) -> List[Dict]:
    """
    Process a single extracted JSON document into chunks with metadata.
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        doc_data = json.load(f)
    
    filename = doc_data['filename']
    company = extract_company_name(filename)
    
    # Combine all pages into full text
    full_text = '\n'.join([page['text'] for page in doc_data['pages']])
    full_text = clean_text(full_text)
    
    # Generate document hash
    doc_hash = generate_doc_hash(full_text)
    
    # Detect headings
    headings = detect_headings(full_text)
    
    # Split into sections
    sections = split_into_sections(full_text, headings)
    
    # Process each section into chunks
    all_chunks = []
    chunk_id = 0
    
    for section in sections:
        section_text = section['text']
        section_heading = section['heading']
        
        # Skip very short sections
        if len(section_text.strip()) < 50:
            continue
        
        # Chunk the section
        chunks = chunk_text_with_overlap(section_text, max_tokens, overlap_tokens)
        
        for chunk in chunks:
            chunk_id += 1
            all_chunks.append({
                'chunk_id': f"{doc_hash}_{chunk_id:04d}",
                'doc_hash': doc_hash,
                'company': company,
                'filename': filename,
                'section_heading': section_heading,
                'heading_type': section.get('heading_type', 'none'),
                'text': chunk['text'],
                'token_count': chunk['token_count'],
                'char_start': section.get('start_char', 0),
                'char_end': section.get('end_char', 0)
            })
    
    return all_chunks

def process_all_documents(
    input_dir: str = 'data/extracted',
    output_file: str = 'data/chunks.jsonl',
    manifest_file: str = 'data/manifest.csv',
    max_tokens: int = 800,
    overlap_tokens: int = 200
):
    """
    Process all extracted JSON files into chunks.
    Save to JSONL and create manifest CSV.
    """
    json_files = list(Path(input_dir).glob('*.json'))
    
    if not json_files:
        print(f"❌ No JSON files found in {input_dir}")
        return
    
    print(f"Found {len(json_files)} documents to process")
    print(f"Max tokens per chunk: {max_tokens}")
    print(f"Overlap tokens: {overlap_tokens}")
    print("🔄 Starting chunking...\n")
    
    all_chunks = []
    manifest_data = []
    
    for json_path in tqdm(json_files, desc="Processing documents"):
        try:
            chunks = process_document(str(json_path), max_tokens, overlap_tokens)
            all_chunks.extend(chunks)
            
            # Add to manifest
            if chunks:
                manifest_data.append({
                    'doc_hash': chunks[0]['doc_hash'],
                    'company': chunks[0]['company'],
                    'filename': chunks[0]['filename'],
                    'total_chunks': len(chunks),
                    'total_tokens': sum(c['token_count'] for c in chunks),
                    'unique_sections': len(set(c['section_heading'] for c in chunks))
                })
        except Exception as e:
            print(f"❌ Error processing {json_path.name}: {e}")
    
    # Save chunks to JSONL
    with open(output_file, 'w', encoding='utf-8') as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    
    # Save manifest to CSV
    manifest_df = pd.DataFrame(manifest_data)
    manifest_df.to_csv(manifest_file, index=False)
    
    # Print summary
    print("\n" + "="*70)
    print("CHUNKING SUMMARY")
    print("="*70)
    print(f"Total documents processed: {len(json_files)}")
    print(f"Total chunks generated: {len(all_chunks)}")
    print(f"Average chunks per document: {len(all_chunks) / len(json_files):.1f}")
    print(f"Total tokens: {sum(c['token_count'] for c in all_chunks):,}")
    print(f"Output saved to: {output_file}")
    print(f"Manifest saved to: {manifest_file}")
    print("="*70)
    print("\nPer-document breakdown:")
    print(manifest_df.to_string(index=False))
    print("="*70)

if __name__ == "__main__":
    process_all_documents()