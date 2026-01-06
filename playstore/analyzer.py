import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import os

try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    print("VADER lexicon not found. Attempting to download...")
    nltk.download('vader_lexicon')
    print("VADER lexicon downloaded successfully.")
except Exception as e:
    print(f"An unexpected error occurred during NLTK download: {e}")



analyzer = SentimentIntensityAnalyzer()

# Function to get the VADER compound score
def get_sentiment_score(text):
    # Pass the analyzer object to the function
    if pd.isna(text) or text == '':
        return 0.0
    
    vs = analyzer.polarity_scores(str(text))
    return vs['compound']

def classify_sentiment(score):
    if score >= 0.05:
        return 'Positive'
    elif score <= -0.05:
        return 'Negative'
    else:
        return 'Neutral'



def run_sentiment_analysis():
    # Define the file paths
    INPUT_FILE = 'blinkit_reviews_last_year_live.csv'
    OUTPUT_FILE = 'blinkit_reviews_with_sentiment.csv'

    # --- Load Data ---
    if not os.path.exists(INPUT_FILE):
        print(f"Error: Scraped file '{INPUT_FILE}' not found. Run the scraper first.")
        return

    try:
        df = pd.read_csv(INPUT_FILE)
        print(f"✅ Successfully loaded data from {INPUT_FILE}. Total reviews: {len(df)}")
    except Exception as e:
        print(f"Error loading CSV file: {e}")
        return

    
    df['Review Content'].fillna('', inplace=True)

    

    print("\n--- Performing Sentiment Analysis (VADER) ---")
    
    # Apply the functions
    df['Compound_Score'] = df['Review Content'].apply(get_sentiment_score)
    df['Sentiment_Label'] = df['Compound_Score'].apply(classify_sentiment)


    # Display the distribution of sentiments
    print("\n--- Sentiment Distribution ---")
    print(df['Sentiment_Label'].value_counts(normalize=True).mul(100).round(1).astype(str) + '%')

    # Save the updated DataFrame
    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')
    print(f"\n✅ Final data saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    run_sentiment_analysis()