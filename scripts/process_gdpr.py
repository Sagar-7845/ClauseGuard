import re
import json
import pandas as pd
from pathlib import Path
from typing import List, Dict, Tuple

def parse_gdpr_text_file(text_file_path: str) -> Dict[int, Dict]:
    """
    Parse the GDPR text file and extract all articles.
    
    Returns:
        Dictionary mapping article_number to article data
    """
    print("="*70)
    print("PARSING GDPR TEXT FILE")
    print("="*70)
    
    # Try different encodings
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    content = None
    
    for encoding in encodings:
        try:
            with open(text_file_path, 'r', encoding=encoding) as f:
                content = f.read()
            print(f"Successfully read file with {encoding} encoding")
            break
        except UnicodeDecodeError:
            continue
    
    if content is None:
        raise Exception("Could not read file with any supported encoding")
    
    # Split by "Article X" pattern
    article_pattern = r'Article (\d+)\n(.*?)\n\n(.*?)(?=\n\nArticle \d+|\Z)'
    matches = re.findall(article_pattern, content, re.DOTALL)
    
    articles = {}
    
    print(f"\nFound {len(matches)} articles")
    
    for match in matches:
        article_num = int(match[0])
        article_title = match[1].strip()
        article_text = match[2].strip()
        
        articles[article_num] = {
            'article_number': article_num,
            'article_title': article_title,
            'text': article_text,
            'text_length': len(article_text)
        }
        
        print(f"  Article {article_num}: {article_title[:50]}... ({len(article_text)} chars)")
    
    return articles


def load_gdpr_csv_metadata(csv_file_path: str) -> Dict[int, Dict]:
    """
    Load GDPR CSV and extract chapter/article metadata.
    
    Returns:
        Dictionary mapping article_number to metadata
    """
    print("\n" + "="*70)
    print("LOADING GDPR CSV METADATA")
    print("="*70)
    
    df = pd.read_csv(csv_file_path)
    
    metadata = {}
    
    for _, row in df.iterrows():
        article_num = int(row['Article Number'])
        
        metadata[article_num] = {
            'chapter_number': int(row['Chapter Number']),
            'chapter_name': row['Chapter Name'],
            'article_number': article_num,
            'article_name': row['Article Name']
        }
    
    print(f"\nLoaded metadata for {len(metadata)} articles")
    print(f"Chapters: {df['Chapter Number'].nunique()}")
    print(f"\nChapter breakdown:")
    chapter_counts = df.groupby('Chapter Name').size()
    for chapter, count in chapter_counts.items():
        print(f"  {chapter}: {count} articles")
    
    return metadata


def merge_gdpr_data(articles: Dict, metadata: Dict) -> List[Dict]:
    """
    Merge parsed text with CSV metadata.
    
    Returns:
        List of complete GDPR article data
    """
    print("\n" + "="*70)
    print("MERGING GDPR DATA")
    print("="*70)
    
    merged_data = []
    
    for article_num in sorted(articles.keys()):
        article_data = articles[article_num]
        meta_data = metadata.get(article_num, {})
        
        # Combine both
        complete_article = {
            'article_number': article_num,
            'article_title': article_data['article_title'],
            'article_name': meta_data.get('article_name', article_data['article_title']),
            'chapter_number': meta_data.get('chapter_number', 0),
            'chapter_name': meta_data.get('chapter_name', 'Unknown'),
            'text': article_data['text'],
            'text_length': article_data['text_length']
        }
        
        merged_data.append(complete_article)
    
    print(f"\nMerged {len(merged_data)} articles")
    
    # Show some examples
    print("\nSample merged articles:")
    for article in merged_data[:3]:
        print(f"\n  Article {article['article_number']}: {article['article_title']}")
        print(f"  Chapter {article['chapter_number']}: {article['chapter_name']}")
        print(f"  Text length: {article['text_length']} chars")
    
    return merged_data


def chunk_gdpr_article(article: Dict, max_tokens: int = 500, overlap: int = 50) -> List[Dict]:
    """
    Chunk a single GDPR article into smaller pieces.
    
    Args:
        article: Complete article data
        max_tokens: Maximum tokens per chunk (approximate)
        overlap: Overlap between chunks in words
    
    Returns:
        List of chunks with metadata
    """
    text = article['text']
    
    # Split into paragraphs (GDPR articles have numbered points)
    paragraphs = re.split(r'\n\n+', text)
    
    chunks = []
    current_chunk = []
    current_tokens = 0
    
    for para in paragraphs:
        # Approximate token count (1 token ~= 0.75 words)
        para_tokens = len(para.split()) * 1.33
        
        if current_tokens + para_tokens > max_tokens and current_chunk:
            # Save current chunk
            chunk_text = '\n\n'.join(current_chunk)
            chunks.append({
                'article_number': article['article_number'],
                'article_title': article['article_title'],
                'article_name': article['article_name'],
                'chapter_number': article['chapter_number'],
                'chapter_name': article['chapter_name'],
                'text': chunk_text,
                'chunk_index': len(chunks),
                'is_complete_article': False
            })
            
            # Start new chunk with overlap
            if len(current_chunk) > 0:
                current_chunk = current_chunk[-1:]  # Keep last paragraph
                current_tokens = len(current_chunk[0].split()) * 1.33
            else:
                current_chunk = []
                current_tokens = 0
        
        current_chunk.append(para)
        current_tokens += para_tokens
    
    # Add final chunk
    if current_chunk:
        chunk_text = '\n\n'.join(current_chunk)
        chunks.append({
            'article_number': article['article_number'],
            'article_title': article['article_title'],
            'article_name': article['article_name'],
            'chapter_number': article['chapter_number'],
            'chapter_name': article['chapter_name'],
            'text': chunk_text,
            'chunk_index': len(chunks),
            'is_complete_article': len(chunks) == 1
        })
    
    # Add total chunks info
    for chunk in chunks:
        chunk['total_chunks'] = len(chunks)
    
    return chunks


def process_all_gdpr_articles(merged_data: List[Dict]) -> List[Dict]:
    """
    Chunk all GDPR articles.
    
    Returns:
        List of all GDPR chunks ready for embedding
    """
    print("\n" + "="*70)
    print("CHUNKING GDPR ARTICLES")
    print("="*70)
    
    all_chunks = []
    
    for article in merged_data:
        chunks = chunk_gdpr_article(article)
        all_chunks.extend(chunks)
        
        if len(chunks) > 1:
            print(f"  Article {article['article_number']}: {len(chunks)} chunks")
    
    print(f"\n  Total articles: {len(merged_data)}")
    print(f"  Total chunks: {len(all_chunks)}")
    print(f"  Average chunks per article: {len(all_chunks)/len(merged_data):.1f}")
    
    return all_chunks


def save_gdpr_chunks(chunks: List[Dict], output_file: str = 'data/gdpr_chunks.jsonl'):
    """Save GDPR chunks to JSONL file."""
    Path(output_file).parent.mkdir(exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    
    print(f"\n  Saved {len(chunks)} chunks to {output_file}")


def create_gdpr_summary(chunks: List[Dict]) -> Dict:
    """Create summary statistics of GDPR data."""
    summary = {
        'total_chunks': len(chunks),
        'total_articles': len(set(c['article_number'] for c in chunks)),
        'total_chapters': len(set(c['chapter_number'] for c in chunks)),
        'chunks_by_chapter': {},
        'articles_by_chapter': {}
    }
    
    # Group by chapter
    for chunk in chunks:
        chapter = chunk['chapter_name']
        if chapter not in summary['chunks_by_chapter']:
            summary['chunks_by_chapter'][chapter] = 0
            summary['articles_by_chapter'][chapter] = set()
        
        summary['chunks_by_chapter'][chapter] += 1
        summary['articles_by_chapter'][chapter].add(chunk['article_number'])
    
    # Convert sets to counts
    summary['articles_by_chapter'] = {
        k: len(v) for k, v in summary['articles_by_chapter'].items()
    }
    
    return summary


def main():
    """Main processing pipeline."""
    print("\n")
    print("#"*70)
    print("# GDPR DATA PROCESSING PIPELINE")
    print("#"*70)
    print("\n")
    
    # File paths
    text_file = 'data/gdpr_articles.txt'  # Your text file
    csv_file = 'data/gdpr_structure.csv'   # Your CSV file
    
    # Check files exist
    if not Path(text_file).exists():
        print(f"Error: {text_file} not found")
        print("Please save your GDPR text as 'data/gdpr_articles.txt'")
        return
    
    if not Path(csv_file).exists():
        print(f"Error: {csv_file} not found")
        print("Please save your GDPR CSV as 'data/gdpr_structure.csv'")
        return
    
    # Step 1: Parse text file
    articles = parse_gdpr_text_file(text_file)
    
    # Step 2: Load CSV metadata
    metadata = load_gdpr_csv_metadata(csv_file)
    
    # Step 3: Merge data
    merged_data = merge_gdpr_data(articles, metadata)
    
    # Step 4: Chunk articles
    all_chunks = process_all_gdpr_articles(merged_data)
    
    # Step 5: Save chunks
    save_gdpr_chunks(all_chunks)
    
    # Step 6: Create summary
    summary = create_gdpr_summary(all_chunks)
    
    # Display summary
    print("\n" + "="*70)
    print("GDPR PROCESSING SUMMARY")
    print("="*70)
    print(f"  Total Articles: {summary['total_articles']}")
    print(f"  Total Chapters: {summary['total_chapters']}")
    print(f"  Total Chunks: {summary['total_chunks']}")
    print(f"\n  Chunks by Chapter:")
    for chapter, count in sorted(summary['chunks_by_chapter'].items()):
        articles = summary['articles_by_chapter'][chapter]
        print(f"    {chapter}: {count} chunks ({articles} articles)")
    
    print("\n" + "="*70)
    print("GDPR data processing complete!")
    print("Ready for embedding generation.")
    print("="*70)


if __name__ == "__main__":
    main()