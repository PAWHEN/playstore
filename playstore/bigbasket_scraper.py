# import pandas as pd
# from google_play_scraper import Sort, reviews, reviews_all 
# from datetime import datetime, timedelta
# import time 

# # --- Configuration ---
# # Updated App ID for the BigBasket application
# APP_ID = 'com.bigbasket.mobileapp' 
# # Updated Output File Name
# OUTPUT_FILE = 'bigbasket_reviews_last_year.csv'

# # Define the cutoff date (1 year ago)
# FILTER_START_DATE = datetime.now() - timedelta(days=365)
# print(f"--- Starting review scrape for reviews newer than: {FILTER_START_DATE.strftime('%Y-%m-%d')} for {APP_ID} ---")

# # --- 1. Custom Looping and Live Fetching ---
# all_reviews = []
# continuation_token = None
# MAX_BATCH_SIZE = 200 # Google Play returns reviews in batches of around 200

# # Loop until all pages are scraped OR the reviews are too old
# while True:
#     try:
#         # The 'reviews' function fetches a single batch (page) of reviews
#         new_reviews, continuation_token = reviews(
#             APP_ID,
#             count=MAX_BATCH_SIZE,
#             continuation_token=continuation_token,
#             lang='en', 
#             country='in', 
#             sort=Sort.NEWEST,  
#         )
        
#         # If no new reviews are returned, we've hit the end of the available data
#         if not new_reviews:
#             print("✅ Reached the end of available reviews.")
#             break
            
#         # Get the date of the newest review in this batch for the live update
#         newest_review_date = new_reviews[0]['at'].strftime('%Y-%m-%d %H:%M:%S')
#         oldest_review_date = new_reviews[-1]['at']

#         # ------------------ LIVE UPDATE ------------------
#         print(f"  > Scraped {len(new_reviews)} reviews. Total: {len(all_reviews) + len(new_reviews)}. Newest Date: {newest_review_date}")
#         # -------------------------------------------------

#         all_reviews.extend(new_reviews)

#         # Check if the oldest review in this batch is older than our 1-year filter
#         if oldest_review_date < FILTER_START_DATE:
#             print("🛑 Oldest review date is past the 1-year cutoff. Stopping scrape.")
#             break
        
#         # Use the sleep parameter to respect Google's limits
#         time.sleep(0.2) # Sleep for 200 milliseconds between batches

#     except Exception as e:
#         print(f"⚠️ Error during scraping. Stopping loop: {e}")
#         break

# # --- 2. Post-Processing and Filtering ---
# if all_reviews:
#     # Convert list to DataFrame and perform the final date filter
#     df = pd.DataFrame(all_reviews)
#     df['at'] = pd.to_datetime(df['at'])
    
#     # Filter only reviews newer than the cutoff date
#     df_filtered = df[df['at'] >= FILTER_START_DATE]
    
#     # Select and rename final columns for clarity
#     df_final = df_filtered[['userName', 'score', 'content', 'at', 'thumbsUpCount', 'reviewCreatedVersion', 'replyContent']]
#     df_final.rename(columns={
#         'userName': 'User Name',
#         'score': 'Star Rating',
#         'content': 'Review Content',
#         'at': 'Review Date',
#         'thumbsUpCount': 'Helpful Votes',
#         'reviewCreatedVersion': 'App Version',
#         'replyContent': 'Developer Reply'
#     }, inplace=True)

#     # Save the filtered DataFrame to a CSV file
#     df_final.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')

#     print(f"\n✅ Total {len(df_final)} reviews from the last year saved to: {OUTPUT_FILE}")
# else:
#     print("\n⚠️ No reviews were fetched.")





import pandas as pd
from google_play_scraper import Sort, reviews, reviews_all 
from datetime import datetime, timedelta
import time 

# --- Configuration ---
# Updated App ID for the BigBasket application
APP_ID = 'com.bigbasket.mobileapp' # NOTE: Your log shows 'com.jpl.jiomart', ensure this matches your script!
OUTPUT_FILE = 'bigbasket_reviews_last_year.csv'

# Define the cutoff date (1 year ago)
FILTER_START_DATE = datetime.now() - timedelta(days=365)
print(f"--- Starting review scrape for reviews newer than: {FILTER_START_DATE.strftime('%Y-%m-%d')} for {APP_ID} ---")

# --- 1. Custom Looping and Live Fetching ---
all_reviews = []
continuation_token = None
MAX_BATCH_SIZE = 200 # Google Play returns reviews in batches of around 200

# Loop until all pages are scraped OR the reviews are too old
while True:
    try:
        # The 'reviews' function fetches a single batch (page) of reviews
        new_reviews, continuation_token = reviews(
            APP_ID,
            count=MAX_BATCH_SIZE,
            continuation_token=continuation_token,
            lang='en', 
            country='in', 
            sort=Sort.NEWEST,  
        )
        
        # If no new reviews are returned, we've hit the end of the available data
        if not new_reviews:
            print("✅ Reached the end of available reviews.")
            break
            
        # Get the date of the newest review in this batch for the live update
        newest_review_date = new_reviews[0]['at'].strftime('%Y-%m-%d %H:%M:%S')
        oldest_review_date = new_reviews[-1]['at']

        # ------------------ LIVE UPDATE ------------------
        print(f"  > Scraped {len(new_reviews)} reviews. Total: {len(all_reviews) + len(new_reviews)}. Newest Date: {newest_review_date}")
        # -------------------------------------------------

        all_reviews.extend(new_reviews)

        # Check if the oldest review in this batch is older than our 1-year filter
        if oldest_review_date < FILTER_START_DATE:
            print("🛑 Oldest review date is past the 1-year cutoff. Stopping scrape.")
            break
        
        # Use the sleep parameter to respect Google's limits
        time.sleep(0.2) # Sleep for 200 milliseconds between batches

    except Exception as e:
        print(f"⚠️ Error during scraping. Stopping loop: {e}")
        break

# --- 2. Post-Processing and Filtering ---
if all_reviews:
    # Convert list to DataFrame and perform the final date filter
    df = pd.DataFrame(all_reviews)
    df['at'] = pd.to_datetime(df['at'])
    
    # Filter only reviews newer than the cutoff date
    df_filtered = df[df['at'] >= FILTER_START_DATE].copy() # Using .copy() for safer Pandas operation
    
    # Select and rename final columns for clarity
    df_final = df_filtered[['userName', 'score', 'content', 'at', 'thumbsUpCount', 'reviewCreatedVersion', 'replyContent']]
    df_final = df_final.rename(columns={
        'userName': 'User Name',
        'score': 'Star Rating',
        'content': 'Review Content',
        'at': 'Review Date',
        'thumbsUpCount': 'Helpful Votes',
        'reviewCreatedVersion': 'App Version',
        'replyContent': 'Developer Reply'
    })

    # Save the filtered DataFrame to a CSV file
    df_final.to_csv(OUTPUT_FILE, index=False, encoding='utf-8')

    print(f"\n✅ Total {len(df_final)} reviews from the last year saved to: {OUTPUT_FILE}")
else:
    print("\n⚠️ No reviews were fetched.")