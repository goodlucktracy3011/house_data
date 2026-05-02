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
    Extracts pronunciation, part of speech, definition, and example sentence.
    Case-insensitive matching.
    """
    results = []
    
    # Step 1: Find word with pronunciation
    word_pron_pattern = rf'\b{re.escape(word)}\s+\(say\s+([^)]+)\)'
    
    for match in re.finditer(word_pron_pattern, pdf_text, re.IGNORECASE):
        pronunciation = match.group(1).strip()
        start_pos = match.end()
        
        # Step 2: Get text after pronunciation
        remaining_text = pdf_text[start_pos:start_pos+1000]
        
        # Find the POS marker (noun:, verb:, etc.)
        pos_pattern = r'(?:noun|verb|adjective|adverb|pronoun|preposition|conjunction|article|interjection)[:\s]*'
        pos_match = re.search(pos_pattern, remaining_text, re.IGNORECASE)
        
        if not pos_match:
            continue
        
        # Get content after POS marker
        after_pos = remaining_text[pos_match.end():]
        
        # Find where next word entry starts (detect by pattern OR substantial spacing)
        next_entry_pattern = r'\s{2,}[a-z]+\s+\(say'
        next_entry = re.search(next_entry_pattern, after_pos, re.IGNORECASE)
        
        if next_entry:
            entry_text = after_pos[:next_entry.start()]
        else:
            entry_text = after_pos
        
        entry_text = entry_text.strip()
        
        # Split definition and example
        # Strategy: Find a capital letter followed by text that contains the word
        # This typically marks the start of the example sentence
        
        # Look for pattern: lowercase/punctuation followed by spaces and capital letter
        def_example_split = re.search(r'([a-z]|[.!?])\s{2,}([A-Z])', entry_text)
        
        if def_example_split:
            split_pos = def_example_split.start(2)  # Position of the capital letter
            definition = entry_text[:split_pos].strip()
            example = entry_text[split_pos:].strip()
            
            # Find period after example
            period_pos = example.find('.')
            if period_pos != -1:
                example = example[:period_pos + 1]
        else:
            # No clear split found, try looking for the word
            word_match = re.search(rf'\b{re.escape(word)}\b', entry_text, re.IGNORECASE)
            if word_match:
                # Extract sentence containing the word
                # Go backwards to find start of sentence (capital letter)
                before_word = entry_text[:word_match.start()]
                match_start = len(before_word)
                
                # Find the last capital letter before or at word position
                capital_positions = [m.start() for m in re.finditer(r'[A-Z]', before_word)]
                if capital_positions:
                    ex_start = capital_positions[-1]
                else:
                    ex_start = 0
                
                definition = before_word[:ex_start].strip()
                example_part = entry_text[ex_start:]
                
                # Find period after word
                after_word = entry_text[word_match.end():]
                period_pos = after_word.find('.')
                if period_pos != -1:
                    example = example_part[:word_match.end() - ex_start + period_pos + 1].strip()
                else:
                    example = example_part.strip()
            else:
                definition = entry_text
                example = ""
        
        if definition or pronunciation:
            results.append({
                'pronunciation': pronunciation,
                'definition': definition,
                'example': example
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
                    if result['pronunciation']:
                        f.write(f"Pronunciation: (say {result['pronunciation']})\n")
                    f.write(f"Definition: {result['definition']}\n")
                    if result['example']:
                        f.write(f"Example Sentence: {result['example']}\n")
                
                f.write("\n")
    
    print(f"Results saved to: {output_file}")

if __name__ == "__main__":
    # Configuration - Modify these values as needed
    PDF_FOLDER = "./pdfs"  # Path to folder containing PDF files
    SEARCH_WORD = "antler"  # Word to search for
    OUTPUT_FILE = "word_results.txt"  # Output file name
    
    process_pdfs_in_folder(PDF_FOLDER, SEARCH_WORD, OUTPUT_FILE)
