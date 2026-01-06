import pandas as pd
import numpy as np
import os
from sklearn.preprocessing import MinMaxScaler

INPUT_FILES = [
    'blinkit_reviews_with_sentiment.csv',
    'jiomart_reviews_last_year_with_sentiment.csv',
    'bigbasket_reviews_last_year_with_sentiment.csv',
    'zepto_reviews_last_year_with_sentiment.csv',
    'swiggy_instamart_reviews_last_year_with_sentiment.csv'
]
OUTPUT_FILE = 'comparison_scorecard.csv'


def calculate_feature_scores(df):
    """Calculates key performance metrics from a single app's review data."""
    total_reviews = len(df)
    
    # 1. Delivery Reliability (Negative Sentiment Volume)
    delivery_neg = df[df['Sentiment_Label'].eq('Negative')]['Review Content'].str.contains('delivery|late|missing|delay|time', case=False, na=False).sum()
    reliability_score = 1 - (delivery_neg / total_reviews)

    # 2. Quality Score
    quality_neg = df[df['Sentiment_Label'].eq('Negative')]['Review Content'].str.contains('rotten|spoiled|bad food|expired|poor quality', case=False, na=False).sum()
    quality_score = 1 - (quality_neg / total_reviews)

    # 3. Pricing/Value Score
    price_neg = df[df['Sentiment_Label'].eq('Negative')]['Review Content'].str.contains('price|discount|fee|expensive|charge', case=False, na=False).sum()
    value_score = 1 - (price_neg / total_reviews)

    # 4. App Stability Score (Positive Sentiment Volume)
    stability_pos = df[df['Sentiment_Label'].eq('Positive')]['Review Content'].str.contains('fast|smooth|easy|quick|interface|search', case=False, na=False).sum()
    stability_score = stability_pos / total_reviews
    
    # 5. Support/Refunds Score
    support_neg = df[df['Sentiment_Label'].eq('Negative')]['Review Content'].str.contains('customer service|refund|support|unhelpful|no response', case=False, na=False).sum()
    support_score = 1 - (support_neg / total_reviews)
    
    # 6. Overall Positive Sentiment Ratio
    pos_count = df['Sentiment_Label'].eq('Positive').sum()
    overall_pos_ratio = pos_count / total_reviews

    return {
        'Delivery Reliability': reliability_score,
        'Product Quality': quality_score,
        'Pricing Value': value_score,
        'App Stability': stability_score,
        'Customer Support': support_score,
        'Overall Positivity': overall_pos_ratio
    }

def normalize_scores(df, columns):
    """Normalizes selected columns in the DataFrame to a 0-1 scale."""
    scaler = MinMaxScaler()
    df[columns] = scaler.fit_transform(df[columns])
    return df


def calculate_all_metrics():
    """
    Loads all individual sentiment files, calculates performance metrics, 
    normalizes the scores, and saves the final scorecard.
    """
    
    # Static list of files and metrics to process
    global INPUT_FILES, OUTPUT_FILE

    final_scores = []
    
    # Iterate through all configured input files
    for file_path in INPUT_FILES:
        if not os.path.exists(file_path):
            print(f"⚠️ Skipping {file_path}: File not found. Ensure scrapers were run.")
            continue
            
        try:
            df = pd.read_csv(file_path)
            
            # Extract App ID from filename (e.g., blinkit_reviews_...)
            app_name = file_path.split('_reviews')[0].capitalize() 
            
            # Calculate the metrics
            scores = calculate_feature_scores(df)
            scores['App Name'] = app_name
            final_scores.append(scores)
            
            print(f"✅ Calculated metrics for {app_name}.")
            
        except Exception as e:
            print(f"❌ Error processing {file_path}: {e}")
            continue

    if not final_scores:
        print("🛑 No data processed. Scorecard generation failed.")
        return

    # Create master DataFrame
    scorecard_df = pd.DataFrame(final_scores)

    # Define columns to normalize (all metric columns except 'App Name')
    metric_cols = scorecard_df.columns.drop('App Name').tolist()

    # Normalize scores to ensure fair comparison
    scorecard_df = normalize_scores(scorecard_df, metric_cols)
    
    # Save the final scorecard CSV
    scorecard_df.to_csv(OUTPUT_FILE, index=False)
    print(f"\n✨ SUCCESS! Comparison scorecard saved to {OUTPUT_FILE}")
    
    return scorecard_df # Return the DataFrame for use in the Flask app

if __name__ == "__main__":
    calculate_all_metrics()