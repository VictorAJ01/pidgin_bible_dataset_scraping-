import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
import re

def scrape_pidgin_bible_full_sentences(books_to_scrape):
    """
    Scrape Pidgin Bible extracting full sentences from span ID to next span ID
    """
    base_url = "https://ebible.org/pcm/"
    csv_filename = 'pidgin_bible_full_sentences.csv'
    
    # Load existing data if available
    if os.path.exists(csv_filename):
        try:
            existing_df = pd.read_csv(csv_filename)
            existing_verses = existing_df.to_dict('records')
            print(f"Loaded existing CSV with {len(existing_verses)} verses")
        except Exception as e:
            print(f"Error reading existing CSV: {e}. Starting fresh.")
            existing_verses = []
    else:
        existing_verses = []
    
    new_verses = []
    
    for book, max_chapter in books_to_scrape.items():
        print(f"\nProcessing {book} (chapters 1-{max_chapter})...")
        
        for chapter in range(1, max_chapter + 1):
            try:
                # Check if this chapter already exists
                chapter_exists = any(
                    v['Book'] == book and v['Chapter'] == chapter 
                    for v in existing_verses + new_verses
                )
                
                if chapter_exists:
                    print(f"  Skipping {book} chapter {chapter} (already exists)")
                    continue
                
                # Format chapter number with leading zero
                chapter_str = str(chapter).zfill(2)
                url = f"{base_url}{book}{chapter_str}.htm"
                print(f"  Scraping: {url}")

                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = requests.get(url, headers=headers, timeout=30)
                if response.status_code != 200:
                    print(f"  Failed to retrieve {book} chapter {chapter}. Status: {response.status_code}")
                    continue

                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find all verse span elements with IDs
                verse_spans = soup.find_all('span', id=re.compile(r'^V\d+'))
                
                chapter_verses = []
                
                # Process each verse span
                for i, verse_span in enumerate(verse_spans):
                    verse_id = verse_span.get('id', '')
                    verse_num = verse_id[1:]  # Remove the 'V' prefix
                    
                    if not verse_num.isdigit():
                        continue
                    
                    # Extract text from this span to the next span
                    verse_text = extract_text_until_next_span(verse_span, verse_spans, i)
                    
                    if verse_text:
                        chapter_verses.append({
                            "Book": book,
                            "Chapter": chapter,
                            "Verse": verse_num,
                            "Text": verse_text,
                            "Version": "Pidgin Bible",
                            "Verse_ID": verse_id
                        })
                
                # Add the new verses to our collection
                new_verses.extend(chapter_verses)
                print(f"  Found {len(chapter_verses)} verses in {book} chapter {chapter}")
                time.sleep(1)  # Delay to avoid being blocked

            except Exception as e:
                print(f"  Error processing {book} chapter {chapter}: {e}")

    # Combine existing verses with new ones
    all_verses = existing_verses + new_verses
    
    # Save to CSV
    df = pd.DataFrame(all_verses)
    df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
    print(f"\nSaved {len(all_verses)} total verses to '{csv_filename}'")
    print(f"Added {len(new_verses)} new verses")

def extract_text_until_next_span(current_span, all_spans, current_index):
    """
    Extract text from the current span until just before the next span
    """
    verse_text = ""
    
    # Start from the current span
    current_element = current_span
    
    # Move to the next sibling and collect text until we hit the next span
    while True:
        current_element = current_element.next_sibling
        
        if current_element is None:
            break
            
        # Check if we've reached the next verse span
        if (hasattr(current_element, 'has_attr') and 
            current_element.has_attr('id') and 
            re.match(r'^V\d+', current_element.get('id', ''))):
            break
            
        # Also check if this element is in our list of spans (for edge cases)
        if current_element in all_spans and current_element != current_span:
            break
            
        # Add text content
        if isinstance(current_element, str):
            verse_text += current_element
        elif hasattr(current_element, 'text'):
            # For elements that might contain other tags, get all text
            verse_text += current_element.get_text()
    
    # Clean up the text
    verse_text = verse_text.strip()
    verse_text = re.sub(r'\s+', ' ', verse_text)  # Normalize whitespace
    
    # Remove any leading numbers or special characters
    verse_text = re.sub(r'^[\d\s\.\-]+', '', verse_text)
    
    # Ensure it's a complete sentence
    if verse_text and not verse_text.endswith(('.', '!', '?', ':')):
        verse_text += '.'
    
    # Capitalize the first letter
    if verse_text:
        verse_text = verse_text[0].upper() + verse_text[1:]
    
    return verse_text

# Alternative approach using parent elements for more reliable extraction
def scrape_pidgin_bible_parent_based(books_to_scrape):
    """
    Alternative approach that uses parent elements to find verse boundaries
    """
    base_url = "https://ebible.org/pcm/"
    csv_filename = 'pidgin_bible_parent_based.csv'
    
    # Load existing data if available
    if os.path.exists(csv_filename):
        try:
            existing_df = pd.read_csv(csv_filename)
            existing_verses = existing_df.to_dict('records')
            print(f"Loaded existing CSV with {len(existing_verses)} verses")
        except Exception as e:
            print(f"Error reading existing CSV: {e}. Starting fresh.")
            existing_verses = []
    else:
        existing_verses = []
    
    new_verses = []
    
    for book, max_chapter in books_to_scrape.items():
        print(f"\nProcessing {book} (chapters 1-{max_chapter})...")
        
        for chapter in range(1, max_chapter + 1):
            try:
                # Check if this chapter already exists
                chapter_exists = any(
                    v['Book'] == book and v['Chapter'] == chapter 
                    for v in existing_verses + new_verses
                )
                
                if chapter_exists:
                    print(f"  Skipping {book} chapter {chapter} (already exists)")
                    continue
                
                # Format chapter number with leading zero
                chapter_str = str(chapter).zfill(2)
                url = f"{base_url}{book}{chapter_str}.htm"
                print(f"  Scraping: {url}")

                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = requests.get(url, headers=headers, timeout=30)
                if response.status_code != 200:
                    print(f"  Failed to retrieve {book} chapter {chapter}. Status: {response.status_code}")
                    continue

                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find all parent elements that contain verses (div with class p or li)
                verse_containers = soup.find_all(['div'], class_=['p', 'li'])
                
                chapter_verses = []
                
                for container in verse_containers:
                    # Find all verse spans in this container
                    verse_spans = container.find_all('span', id=re.compile(r'^V\d+'))
                    
                    for i, verse_span in enumerate(verse_spans):
                        verse_id = verse_span.get('id', '')
                        verse_num = verse_id[1:]  # Remove the 'V' prefix
                        
                        if not verse_num.isdigit():
                            continue
                        
                        # Extract text from this verse to the next verse in the same container
                        verse_text = extract_text_from_container(verse_span, verse_spans, i, container)
                        
                        if verse_text:
                            chapter_verses.append({
                                "Book": book,
                                "Chapter": chapter,
                                "Verse": verse_num,
                                "Text": verse_text,
                                "Version": "Pidgin Bible",
                                "Verse_ID": verse_id
                            })
                
                # Add the new verses to our collection
                new_verses.extend(chapter_verses)
                print(f"  Found {len(chapter_verses)} verses in {book} chapter {chapter}")
                time.sleep(1)  # Delay to avoid being blocked

            except Exception as e:
                print(f"  Error processing {book} chapter {chapter}: {e}")

    # Combine existing verses with new ones
    all_verses = existing_verses + new_verses
    
    # Save to CSV
    df = pd.DataFrame(all_verses)
    df.to_csv(csv_filename, index=False, encoding='utf-8-sig')
    print(f"\nSaved {len(all_verses)} total verses to '{csv_filename}'")
    print(f"Added {len(new_verses)} new verses")

def extract_text_from_container(verse_span, verse_spans, current_index, container):
    """
    Extract text from a verse span within its container until the next verse span
    """
    verse_text = ""
    
    # Start from the current span
    current_element = verse_span
    
    # Move to the next sibling and collect text until we hit the next verse span or end of container
    while True:
        current_element = current_element.next_sibling
        
        if current_element is None:
            break
            
        # Check if we've reached the next verse span
        if current_element in verse_spans and current_element != verse_span:
            break
            
        # Check if we've reached the end of the container
        if current_element == container.contents[-1]:
            break
            
        # Add text content
        if isinstance(current_element, str):
            verse_text += current_element
        elif hasattr(current_element, 'text'):
            # For elements that might contain other tags, get all text
            verse_text += current_element.get_text()
    
    # Clean up the text
    verse_text = verse_text.strip()
    verse_text = re.sub(r'\s+', ' ', verse_text)  # Normalize whitespace
    
    # Remove any leading numbers or special characters
    verse_text = re.sub(r'^[\d\s\.\-]+', '', verse_text)
    
    # Ensure it's a complete sentence
    if verse_text and not verse_text.endswith(('.', '!', '?', ':')):
        verse_text += '.'
    
    # Capitalize the first letter
    if verse_text:
        verse_text = verse_text[0].upper() + verse_text[1:]
    
    return verse_text

# Example usage:
if __name__ == "__main__":
    # Define the books to scrape
    books = {
        "1SA": 31, 
        "2SA": 24, 
        "1KI": 22, 
        "2KI": 25, 
        "1CH": 29, 
        "PRO": 31,
        "1PE": 5, 
        "2PE": 16, 
        "1TI": 6,
        "2TI": 4, 
        "TIT": 3,
        "MAT": 28,
        "MRK": 16,
        "LUK": 24,
        "JHN": 21,
    }
    
    # print("Scraping Pidgin Bible with full sentences between span IDs...")
    # scrape_pidgin_bible_full_sentences(books)
    
    print("\nTrying parent-based approach for comparison...")
    scrape_pidgin_bible_parent_based(books)

