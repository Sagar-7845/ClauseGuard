import fitz  # PyMuPDF
import json
import os
from pathlib import Path
from tqdm import tqdm

def extract_pdf_with_metadata(pdf_path, output_dir='data/extracted'):
    """
    Extract text from PDF with page numbers and character offsets.
    Returns structured JSON with metadata for highlighting later.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    pdf_name = Path(pdf_path).stem
    doc = fitz.open(pdf_path)
    
    extracted_data = {
        'filename': pdf_name,
        'total_pages': len(doc),
        'pages': []
    }
    
    char_offset = 0
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        
        page_data = {
            'page_number': page_num + 1,
            'text': text,
            'char_start': char_offset,
            'char_end': char_offset + len(text)
        }
        
        extracted_data['pages'].append(page_data)
        char_offset += len(text) + 1  # +1 for page separator
    
    # Save to JSON
    output_file = Path(output_dir) / f"{pdf_name}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(extracted_data, f, indent=2, ensure_ascii=False)
    
    doc.close()
    return extracted_data

def extract_all_pdfs(raw_dir='data/raw', output_dir='data/extracted'):
    """Extract all PDFs from raw directory."""
    pdf_files = list(Path(raw_dir).glob('*.pdf'))
    
    if not pdf_files:
        print(f"❌ No PDF files found in {raw_dir}")
        return
    
    print(f"Found {len(pdf_files)} PDF files")
    print("Starting extraction...\n")
    
    results = []
    for pdf_path in tqdm(pdf_files, desc="Extracting PDFs"):
        try:
            data = extract_pdf_with_metadata(str(pdf_path), output_dir)
            results.append({
                'file': pdf_path.name,
                'pages': data['total_pages'],
                'status': '✅ Success'
            })
        except Exception as e:
            results.append({
                'file': pdf_path.name,
                'pages': 0,
                'status': f'❌ Error: {str(e)}'
            })
    
    # Print summary
    print("\n" + "="*60)
    print("EXTRACTION SUMMARY")
    print("="*60)
    for r in results:
        print(f"{r['status']:15} | {r['file']:30} | Pages: {r['pages']}")
    print("="*60)

if __name__ == "__main__":
    extract_all_pdfs()