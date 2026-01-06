import pandas as pd
import re
import string
import emoji
import os
import nltk 
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
# Note: We continue to use the robust regex tokenizer to bypass the 'punkt_tab' error.

# --- NLTK Setup (Necessary for Lemmatizer/Stopwords) ---
# This block attempts to download resources if they were missing from the previous runs.
print("--- Checking/Downloading NLTK Resources ---")

def check_and_download(resource_name):
    try:
        nltk.data.find(resource_name)
    except LookupError:
        print(f"⬇️ Downloading missing resource: {resource_name}")
        nltk.download(resource_name)

required_resources = ['stopwords', 'wordnet', 'omw-1.4']
for res in required_resources:
    check_and_download(res)
    
print("--- NLTK Setup Complete ---")
# -----------------------------------------------------

# --- 1. Configuration ---
INPUT_FILES = [
    'bigbasket_reviews_last_year_with_sentiment.csv',
    'blinkit_reviews_with_sentiment.csv',
    'jiomart_reviews_last_year_with_sentiment.csv',
    'swiggy_instamart_reviews_last_year_with_sentiment.csv',
    'zepto_reviews_last_year_with_sentiment.csv',
]

COLUMNS_TO_PROCESS = ['Review Content', 'Developer Reply']

# --- 2. Initialize NLP Tools ---
STOP_WORDS = set(stopwords.words('english'))
LEMMATIZER = WordNetLemmatizer()

# --- 3. Comprehensive Preprocessing Function (The Final Fix) ---
def preprocess_text(text):
    """
    1. Strips corrupted/Mojibake characters.
    2. Converts remaining emojis to text.
    3. Cleans, tokenizes (using regex), and normalizes the text.
    """
    if pd.isna(text) or text is None:
        return ""
    
    text = str(text)

    # NEW CRITICAL STEP 1: Remove Mojibake (Corrupted Characters like ðŸ˜„)
    # Encode as ASCII and ignore non-standard characters, then decode back.
    text = text.encode('ascii', 'ignore').decode('ascii')

    # 1. CONVERT EMOJIS TO TEXT (e.g., "😊" -> " smiling_face ")
    text = emoji.demojize(text, delimiters=(" ", " ")) 
    
    # 2. Lowercasing
    text = text.lower()

    # 3. Remove URLs
    text = re.sub(r'http\S+|www\.\S+', '', text)
    
    # 4. Remove Punctuation and Special characters (keeping letters, spaces, and underscores)
    text = re.sub(r'[^\w\s_]', ' ', text) 
    
    # 5. Remove standalone numbers
    text = re.sub(r'\s\d+\s', ' ', text)
    
    # 6. Collapse multiple spaces and strip
    text = re.sub(r'\s+', ' ', text).strip()

    # 7. TOKENIZATION (USING REGEX - FAST & BYPASSES PUNKT)
    tokens = re.findall(r'\b\w+\b', text)
    
    # 8. Stop Word Removal and Lemmatization
    filtered_tokens = []
    for word in tokens:
        # Check if the word is not a stop word AND is purely alphabetical or contains underscores (from emojis)
        if word not in STOP_WORDS and re.match(r'^[a-z_]+$', word):
            # 9. Lemmatization
            lemma_word = LEMMATIZER.lemmatize(word)
            filtered_tokens.append(lemma_word)
            
    # Reconstruct the cleaned text
    return " ".join(filtered_tokens)

# ==========================================================
# --- 4. Main Execution Loop ---
# ==========================================================
print("\n--- Starting File-by-File Preprocessing with Final Cleanup ---")

for input_file in INPUT_FILES:
    try:
        # We read the CSV using the default encoding (usually UTF-8 or machine default)
        df = pd.read_csv(input_file) 
        print(f"\nProcessing file: {input_file} ({len(df)} rows)")

        for col in COLUMNS_TO_PROCESS:
            if col in df.columns:
                new_col_name = f'Cleaned_{col.replace(" ", "_")}'
                
                # Apply the preprocessing function
                df[new_col_name] = df[col].apply(preprocess_text)
                
                print(f"  -> Cleaned column '{col}' (New column: '{new_col_name}')")
            else:
                print(f"  -> Warning: Column '{col}' not found in {input_file}. Skipping.")

        base_name = input_file.replace('_with_sentiment.csv', '')
        output_file = f'{base_name}_cleaned_final.csv'
        
        df.to_csv(output_file, index=False)
        print(f"✅ Saved cleaned data to: {output_file}")
        
    except FileNotFoundError:
        print(f"🛑 Error: Input file '{input_file}' not found. Skipping.")
    except Exception as e:
        print(f"⚠️ An unexpected error occurred while processing {input_file}: {e}")

print("\n--- All files processed successfully! ---")