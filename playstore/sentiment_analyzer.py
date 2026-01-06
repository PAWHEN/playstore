import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import os
import sys

# --- CONFIGURATION ---
# List of input files to process (assumes they are in the same directory)
INPUT_FILES = [
    'blinkit_reviews_last_year.csv',
    'jiomart_reviews_last_year.csv',
    'bigbasket_reviews_last_year.csv',
    'zepto_reviews_last_year.csv',
    'swiggy_instamart_reviews_last_year.csv'
]
OUTPUT_SUFFIX = '_with_sentiment.csv'


# --- Download the VADER lexicon Robustly ---
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    print("VADER lexicon not found. Attempting to download...")
    nltk.download('vader_lexicon')
    print("VADER lexicon downloaded successfully.")
except Exception as e:
    print(f"An unexpected error occurred during NLTK download: {e}")
    sys.exit(1)


# ========================================================
# 1. FUNCTION DEFINITIONS 
# ========================================================

# Initialize the VADER Sentiment Analyzer once globally
analyzer = SentimentIntensityAnalyzer()

# Function to get the VADER compound score
def get_sentiment_score(text):
    if pd.isna(text) or text == '':
        return 0.0
    
    # Ensure text is converted to string before analysis
    vs = analyzer.polarity_scores(str(text))
    return vs['compound']

# Function to classify the score into Positive, Negative, or Neutral
def classify_sentiment(score):
    if score >= 0.05:
        return 'Positive'
    elif score <= -0.05:
        return 'Negative'
    else:
        return 'Neutral'

# ========================================================
# 2. ANALYSIS WORKFLOW
# ========================================================

def run_sentiment_analysis_pipeline():
    print("\n--- Starting Batch Sentiment Analysis ---")
    
    for input_file in INPUT_FILES:
        output_file = input_file.replace('.csv', OUTPUT_SUFFIX)
        
        # --- Load Data ---
        if not os.path.exists(input_file):
            print(f"⚠️ Skipping '{input_file}': File not found.")
            continue

        try:
            df = pd.read_csv(input_file)
            print(f"\n✅ Processing '{input_file}' ({len(df)} reviews)...")
        except Exception as e:
            print(f"❌ Error loading '{input_file}': {e}. Skipping.")
            continue

        # --- Preprocessing ---
        # Handle missing review content (critical for VADER)
        df['Review Content'].fillna('', inplace=True)

        # --- SENTIMENT ANALYSIS EXECUTION ---
        df['Compound_Score'] = df['Review Content'].apply(get_sentiment_score)
        df['Sentiment_Label'] = df['Compound_Score'].apply(classify_sentiment)

        # --- Final Output and Saving ---
        total_reviews = len(df)
        positive_count = df['Sentiment_Label'].eq('Positive').sum()
        negative_count = df['Sentiment_Label'].eq('Negative').sum()
        
        print(f"   > Analysis complete: Positive={positive_count}, Negative={negative_count}")
        
        # Save the updated DataFrame
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"   > Results saved to: '{output_file}'")
    
    print("\n--- Batch Analysis Complete for all files in the list. ---")


if __name__ == "__main__":
    run_sentiment_analysis_pipeline()