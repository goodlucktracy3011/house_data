import os
import re
from PyPDF2 import PdfReader

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file."""
    text = ""
    with open(pdf_path, 'rb') as file:
        reader = PdfReader(file)
        for page in reader.pages:
            text += page.extract_text()
    return text

def find_word_definition(pdf_text, word):
    """
    Find the definition and example sentence for a word.
    Looks for the word followed by a colon or similar pattern.
    Case-insensitive matching.
    """
    # Case-insensitive regex pattern for the word
    # Match word followed by colon, semicolon, or definition pattern
    pattern = rf'\b{re.escape(word)}\b\s*[:;]?\s*([^.!?]*[.!?])'
    
    matches = re.finditer(pattern, pdf_text, re.IGNORECASE)
    results = []
    
    for match in matches:
        full_sentence = match.group(0).strip()
        definition = match.group(1).strip()
        
        # Try to find the next sentence (example sentence)
        start_pos = match.end()
        next_sentence_pattern = r'([^.!?]*[.!?])'
        next_match = re.search(next_sentence_pattern, pdf_text[start_pos:start_pos+500])
        
        example_sentence = ""
        if next_match:
            example_sentence = next_match.group(1).strip()
        
        results.append({
            'definition': definition,
            'example': example_sentence
        })
    
    return results

def process_pdfs_in_folder(folder_path, word, output_file):
    """
    Process all PDF files in a folder and extract definitions for a given word.
    Save results to a text file.
    """
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist.")
        return
    
    pdf_files = [f for f in os.listdir(folder_path) if f.endswith('.pdf')]
    
    if not pdf_files:
        print(f"No PDF files found in '{folder_path}'")
        return
    
    all_results = []
    
    for pdf_file in pdf_files:
        pdf_path = os.path.join(folder_path, pdf_file)
        print(f"Processing: {pdf_file}")
        
        try:
            pdf_text = extract_text_from_pdf(pdf_path)
            results = find_word_definition(pdf_text, word)
            
            if results:
                all_results.append({
                    'file': pdf_file,
                    'results': results
                })
        except Exception as e:
            print(f"Error processing {pdf_file}: {e}")
    
    # Save results to text file
    with open(output_file, 'w', encoding='utf-8') as f:
        if not all_results:
            f.write(f"No matches found for word: '{word}'\n")
        else:
            f.write(f"Search Results for: {word}\n")
            f.write("=" * 60 + "\n\n")
            
            for item in all_results:
                f.write(f"File: {item['file']}\n")
                f.write("-" * 60 + "\n")
                
                for i, result in enumerate(item['results'], 1):
                    f.write(f"\nMatch {i}:\n")
                    f.write(f"Definition: {result['definition']}\n")
                    f.write(f"Example Sentence: {result['example']}\n")
                
                f.write("\n")
    
    print(f"Results saved to: {output_file}")

if __name__ == "__main__":
    # Configuration - Modify these values as needed
    PDF_FOLDER = "./pdfs"  # Path to folder containing PDF files
    SEARCH_WORD = "antler"  # Word to search for
    OUTPUT_FILE = "word_results.txt"  # Output file name
    
    process_pdfs_in_folder(PDF_FOLDER, SEARCH_WORD, OUTPUT_FILE)
