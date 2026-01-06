# import pandas as pd
# import matplotlib.pyplot as plt
# from fpdf import FPDF
# from datetime import datetime
# import os
# import sys
# import ollama
# import json

# # --- CONFIGURATION ---
# OLLAMA_MODEL = 'llama3'  # Ensure this model is pulled and running in Ollama
# CRITICAL_CATEGORIES = ["Delivery Speed", "Product Quality (Freshness)", "App Bugs/UI", 
#                        "Pricing/Promotions", "Customer Service/Refunds", "Policy/Other"]
# INPUT_FILE = 'blinkit_reviews_with_sentiment.csv'
# PDF_OUTPUT_NAME = 'Blinkit_Product_Report.pdf'
# TEMP_CHART_FILE = 'negative_reviews_chart.png'

# # ========================================================
# # 1. LLM COMMUNICATION AND ANALYSIS
# # ========================================================

# def llm_categorize_and_recommend(reviews_list):
#     """Uses Ollama to categorize reviews and synthesize recommendations."""
    
#     reviews_text = "\n---\n".join(reviews_list)
    
#     # 1. PROMPT: Categorization (Requesting Structured JSON)
#     category_prompt = f"""
#     You are an expert data analyst. Your task is to read a batch of negative customer reviews and assign each review to ONE of the following categories: {CRITICAL_CATEGORIES}.

#     Count the total number of reviews assigned to each category.

#     RULES:
#     1. Only use the categories provided.
#     2. Output ONLY a clean JSON object with the category names as keys and the counts as integer values. Do not include any other text, explanation, or markdown formatting outside the JSON object.

#     REVIEWS:
#     ---
#     {reviews_text}
#     ---
#     """
    
#     # 2. Ollama Call for Categorization
#     try:
#         response = ollama.generate(
#             model=OLLAMA_MODEL,
#             prompt=category_prompt,
#             format='json'  # Request JSON output
#         )
#         category_counts_raw = json.loads(response['response'])
        
#         # 🟢 CRITICAL FIX for TypeError: Ensure all values are integers
#         category_counts = {
#             k: int(v) if str(v).isdigit() else 0 # Robust casting with fallback
#             for k, v in category_counts_raw.items()
#         }
        
#     except Exception as e:
#         # Fallback for Ollama connection or JSON parsing errors
#         print(f"⚠️ Error in LLM Categorization: {e}. Using zero fallback counts.")
#         category_counts = {cat: 0 for cat in CRITICAL_CATEGORIES}


#     # 3. PROMPT: Recommendation Generation (Synthesis)
#     recommendation_prompt = f"""
#     You are a Senior Product Manager at Blinkit. I have categorized the recent critical customer complaints.

#     The counts per category are: {json.dumps(category_counts)}.

#     Based on the highest volume complaints, provide an Executive Summary and 3 highly specific, actionable recommendations (with an estimated 'Action Owner') that the product and operations teams can implement immediately.

#     Format the summary and recommendations using Markdown.
#     """
    
#     # 4. Ollama Call for Recommendation Text
#     try:
#         response = ollama.generate(
#             model=OLLAMA_MODEL,
#             prompt=recommendation_prompt
#         )
#         recommendation_text = response['response']
#     except Exception as e:
#         recommendation_text = f"Error generating recommendations: {e}"

#     return category_counts, recommendation_text


# # ========================================================
# # 2. VISUALIZATION AND PDF GENERATION (FPDF and Matplotlib)
# # ========================================================

# def create_bar_chart(category_counts, start_date, end_date):
#     """Creates a Matplotlib bar chart and saves it as a PNG image."""
    
#     # Filter out categories with zero counts
#     category_data = {k: v for k, v in category_counts.items() if v > 0}
    
#     # 🟢 CRITICAL FIX: Check if the dictionary is empty before using zip(*sorted())
#     if not category_data:
#         # If no data exists after filtering, create a dummy entry to prevent crash
#         print("⚠️ Chart data is empty. Generating a zero-count graph.")
#         category_data = {"No Critical Issues Detected": 0}

#     # Now that we know category_data is NOT empty, we can safely sort and unpack:
#     categories, counts = zip(*sorted(category_data.items(), key=lambda x: x[1], reverse=True))

#     plt.figure(figsize=(10, 6))
#     ax = plt.gca() 

#     # Create horizontal bar chart
#     plt.barh(categories, counts, color='#FF6347') 
    
#     # Add counts to the end of the bars
#     for index, value in enumerate(counts):
#         # Only add text labels if value > 0 (to avoid clutter if using the dummy 0 entry)
#         if value > 0:
#              plt.text(value, index, f' {value}')
        
#     plt.xlabel('Total Negative Reviews Count')
#     plt.title(f'Negative Review Breakdown by Category\n{start_date.strftime("%d/%m/%y")} - {end_date.strftime("%d/%m/%y")}')
    
#     # Clean up the chart borders
#     ax.spines['right'].set_visible(False)
#     ax.spines['top'].set_visible(False)
    
#     plt.savefig(TEMP_CHART_FILE, bbox_inches='tight')
#     plt.close()
#     return TEMP_CHART_FILE

# class PDF(FPDF):
#     """Custom FPDF class for report styling."""
#     def header(self):
#         self.set_font('Arial', 'B', 16)
#         self.cell(0, 10, "Blinkit Customer Insight Report", 0, 1, 'C')
#     def footer(self):
#         self.set_y(-15)
#         self.set_font('Arial', 'I', 8)
#         self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

# def generate_pdf_report(recommendations_text, chart_path, date_range_str):
#     """Compiles text and the chart into a clean PDF."""
#     pdf = PDF()
#     pdf.add_page()
    
#     pdf.set_font("Arial", "", 12)
#     pdf.cell(0, 8, f"Analysis Period: {date_range_str}", 0, 1, 'C')
#     pdf.ln(5)

#     pdf.set_font("Arial", "", 10)
    
#     # Simple markdown conversion for FPDF (removing ** and ###)
#     text_to_add = recommendations_text.replace("###", "\n\n") 
#     text_to_add = text_to_add.replace("**", "") 
    
#     pdf.multi_cell(0, 5, text_to_add)
#     pdf.ln(10)
    
#     # Add Chart
#     pdf.set_font("Arial", "B", 14)
#     pdf.cell(0, 10, "Visualization of Critical Themes", 0, 1, 'L')
    
#     pdf.image(chart_path, x=15, y=pdf.get_y(), w=180)
    
#     pdf_output_name = f'Blinkit_Product_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
#     pdf.output(pdf_output_name, 'F')
    
#     # Clean up the temporary chart image
#     os.remove(chart_path)
    
#     return pdf_output_name

# # ========================================================
# # 3. MAIN EXECUTION FLOW (Accepts Command-Line Arguments)
# # ========================================================

# def run_report_pipeline(start_date_str, end_date_str):
#     # --- 3.1. Date Parsing and Filtering ---
#     try:
#         # Streamlit passes YYYY-MM-DD; we parse that format
#         start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
#         end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
#         date_range_str = f'{start_date.strftime("%d/%m/%y")} to {end_date.strftime("%d/%m/%y")}'
        
#         df = pd.read_csv(INPUT_FILE)
#         df['Review Date'] = pd.to_datetime(df['Review Date'])

#         # Filter for the date range AND problem sentiments
#         critical_df = df[
#             (df['Review Date'] >= start_date) & 
#             (df['Review Date'] <= end_date) & 
#             (df['Sentiment_Label'].isin(['Negative', 'Neutral']))
#         ]
        
#         if critical_df.empty:
#             print("🛑 No critical reviews found for the specified date range. Report aborted.")
#             return

#         reviews_for_llm = critical_df['Review Content'].tolist()
#         print(f"✅ Filtered {len(critical_df)} critical reviews for LLM analysis.")

#     except Exception as e:
#         print(f"Error during data loading or date filtering: {e}. Ensure CSV columns are correct.")
#         sys.exit(1)


#     # --- 3.2. LLM ASPECT-BASED ANALYSIS & RECOMMENDATION ---
#     print(f"🧠 Sending {len(reviews_for_llm)} reviews to Ollama ({OLLAMA_MODEL}) for categorization...")
#     category_counts, recommendations_text = llm_categorize_and_recommend(reviews_for_llm)

#     # --- 3.3. Visualization and PDF Output ---
#     print("📊 Generating bar chart and compiling final PDF report...")
#     chart_path = create_bar_chart(category_counts, start_date, end_date)
#     pdf_file = generate_pdf_report(recommendations_text, chart_path, date_range_str)
    
#     print(f"\n✨ SUCCESS! PDF Report generated: {pdf_file}")


# if __name__ == "__main__":
#     # This block executes when the script is run directly (by Streamlit)
#     if len(sys.argv) != 3:
#         print("Error: This script requires two date arguments (Start Date and End Date).")
#         sys.exit(1)
        
#     start_date_str = sys.argv[1]
#     end_date_str = sys.argv[2]
    
#     # Check Ollama status before spending time on analysis
#     try:
#         ollama.list() 
#     except Exception:
#         print("🚨 Ollama connection failed. Ensure the Ollama server is running (run 'ollama serve' in a separate terminal).")
#         sys.exit(1)

#     run_report_pipeline(start_date_str, end_date_str)


































































# import pandas as pd
# import matplotlib.pyplot as plt
# from fpdf import FPDF
# from datetime import datetime
# import os
# import sys
# import ollama
# import json
# from wordcloud import WordCloud, STOPWORDS

# # --- CONFIGURATION ---
# OLLAMA_MODEL = 'llama3'  # Ensure this model is pulled and running in Ollama
# CRITICAL_CATEGORIES = ["Delivery Speed", "Product Quality (Freshness)", "App Bugs/UI", 
#                        "Pricing/Promotions", "Customer Service/Refunds", "Policy/Other"]
# INPUT_FILE = 'blinkit_reviews_with_sentiment.csv'
# TEMP_CHART_FILE = 'temp_report_chart.png'

# # ========================================================
# # 1. LLM COMMUNICATION AND ANALYSIS
# # ========================================================

# def llm_categorize_and_recommend(reviews_list):
#     """Uses Ollama to categorize reviews and synthesize recommendations."""
    
#     reviews_text = "\n---\n".join(reviews_list)
    
#     # 1. PROMPT: Categorization (Requesting Structured JSON)
#     category_prompt = f"""
#     You are an expert data analyst. Your task is to read a batch of negative customer reviews and assign each review to ONE of the following categories: {CRITICAL_CATEGORIES}.

#     Count the total number of reviews assigned to each category.

#     RULES:
#     1. Only use the categories provided.
#     2. Output ONLY a clean JSON object with the category names as keys and the counts as integer values. Do not include any other text, explanation, or markdown formatting outside the JSON object.

#     REVIEWS:
#     ---
#     {reviews_text}
#     ---
#     """
    
#     # 2. Ollama Call for Categorization
#     try:
#         response = ollama.generate(
#             model=OLLAMA_MODEL,
#             prompt=category_prompt,
#             format='json'  # Request JSON output
#         )
        
#         raw_json_response = response['response']
        
#         # 🟢 DEBUG CHECK: Print the raw output to the console for verification
#         print("\n--- RAW OLLAMA CATEGORIZATION JSON ---")
#         print(raw_json_response)
#         print("--------------------------------------")
        
#         category_counts_raw = json.loads(raw_json_response)
        
#         # CRITICAL FIX: Ensure all values are integers for plotting/filtering
#         category_counts = {
#             k: int(v) if str(v).isdigit() else 0 
#             for k, v in category_counts_raw.items()
#         }
        
#     except Exception as e:
#         # Fallback for Ollama connection or JSON parsing errors
#         print(f"⚠️ Error in LLM Categorization: {e}. Using zero fallback counts.")
#         category_counts = {cat: 0 for cat in CRITICAL_CATEGORIES}


#     # 3. PROMPT: Recommendation Generation (Synthesis)
#     recommendation_prompt = f"""
#     You are a Senior Product Manager at Blinkit. I have categorized the recent critical customer complaints.

#     The counts per category are: {json.dumps(category_counts)}.

#     Based on the highest volume complaints, provide an Executive Summary and 3 highly specific, actionable recommendations (with an estimated 'Action Owner') that the product and operations teams can implement immediately.

#     Format the summary and recommendations using Markdown.
#     """
    
#     # 4. Ollama Call for Recommendation Text
#     try:
#         response = ollama.generate(
#             model=OLLAMA_MODEL,
#             prompt=recommendation_prompt
#         )
#         recommendation_text = response['response']
#     except Exception as e:
#         recommendation_text = f"Error generating recommendations: {e}"

#     return category_counts, recommendation_text


# # ========================================================
# # 2. VISUALIZATION FUNCTIONS
# # ========================================================

# def create_bar_chart(category_counts, start_date, end_date):
#     """Creates a Matplotlib bar chart and saves it as a PNG image."""
    
#     category_data = {k: v for k, v in category_counts.items() if v > 0}
    
#     if not category_data:
#         # Fallback to display 'No Data' if all counts were zeroed out
#         category_data = {"No Critical Issues Detected": 0}
    
#     categories, counts = zip(*sorted(category_data.items(), key=lambda x: x[1], reverse=True))

#     plt.figure(figsize=(10, 6))
#     ax = plt.gca() 

#     plt.barh(categories, counts, color='#FF6347') 
    
#     for index, value in enumerate(counts):
#         if value > 0:
#              plt.text(value, index, f' {value}')
        
#     plt.xlabel('Total Negative Reviews Count')
#     plt.title(f'Negative Review Breakdown by Category\n{start_date.strftime("%d/%m/%y")} - {end_date.strftime("%d/%m/%y")}')
    
#     ax.spines['right'].set_visible(False)
#     ax.spines['top'].set_visible(False)
    
#     plt.savefig(TEMP_CHART_FILE, bbox_inches='tight')
#     plt.close()
#     return TEMP_CHART_FILE

# def create_star_distribution_chart(df, path):
#     """Creates a Pie Chart showing the distribution of Star Ratings."""
#     rating_counts = df['Star Rating'].value_counts().sort_index()
    
#     plt.figure(figsize=(8, 8))
#     colors = ['#F44336', '#FF9800', '#FFC107', '#4CAF50', '#8BC34A'] 
    
#     plt.pie(rating_counts, 
#             labels=[f'{r} Star ({c})' for r, c in rating_counts.items()], 
#             autopct='%1.1f%%', 
#             startangle=90, 
#             colors=colors)
#     plt.title('Overall Star Rating Distribution')
#     plt.savefig(path, bbox_inches='tight')
#     plt.close()
#     return path

# def create_sentiment_trend_chart(df, start_date, end_date, path):
#     """Creates a Line Chart showing average daily sentiment over time."""
    
#     df['Review Date'] = pd.to_datetime(df['Review Date'])
    
#     df_trend = df[(df['Review Date'] >= start_date) & (df['Review Date'] <= end_date)]
#     daily_sentiment = df_trend.set_index('Review Date')['Compound_Score'].resample('D').mean().fillna(0)
    
#     plt.figure(figsize=(10, 5))
#     daily_sentiment.plot(kind='line', color='#007BFF', marker='.', linestyle='-')
    
#     plt.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.6)
#     plt.title(f'Average Daily Sentiment Trend\n({start_date.strftime("%d/%m/%y")} to {end_date.strftime("%d/%m/%y")})')
#     plt.xlabel('Date')
#     plt.ylabel('Average Compound Score')
#     plt.grid(True, linestyle=':', alpha=0.7)
    
#     plt.savefig(path, bbox_inches='tight')
#     plt.close()
#     return path

# def create_word_cloud_chart(df, sentiment_label, path):
#     """Generates a Word Cloud from reviews of a specific sentiment."""
    
#     text = " ".join(review for review in df[df['Sentiment_Label'] == sentiment_label]['Review Content'].astype(str))
    
#     custom_stopwords = STOPWORDS.union({'app', 'blinkit', 'good', 'great', 'delivery', 'service', 'time', 'product', 'order'})

#     wordcloud = WordCloud(width=800, height=400, 
#                           background_color="white",
#                           stopwords=custom_stopwords, 
#                           min_font_size=10).generate(text)
    
#     plt.figure(figsize=(10, 5))
#     plt.imshow(wordcloud, interpolation='bilinear')
#     plt.axis("off")
#     plt.title(f"Top Keywords in {sentiment_label} Reviews")
    
#     plt.savefig(path, bbox_inches='tight')
#     plt.close()
#     return path


# # ========================================================
# # 3. PDF COMPILATION FUNCTION
# # ========================================================

# class PDF(FPDF):
#     """Custom FPDF class for report styling."""
#     def header(self):
#         self.set_font('Arial', 'B', 16)
#         self.cell(0, 10, "Blinkit Customer Insight Report", 0, 1, 'C')
#     def footer(self):
#         self.set_y(-15)
#         self.set_font('Arial', 'I', 8)
#         self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

# def generate_pdf_report(recommendations_text, chart_data, date_range_str, df_all):
#     """Compiles all charts and text into a final PDF."""
    
#     pdf = PDF()
#     pdf.add_page()
    
#     # --- Page 1: Executive Summary & Bar Chart ---
#     pdf.set_font("Arial", "", 12)
#     pdf.cell(0, 8, f"Analysis Period: {date_range_str}", 0, 1, 'C')
#     pdf.ln(5)

#     pdf.set_font("Arial", "", 10)
    
#     text_to_add = recommendations_text.replace("###", "\n\n") 
#     text_to_add = text_to_add.replace("**", "") 
#     pdf.multi_cell(0, 5, text_to_add)
#     pdf.ln(10)
    
#     # Add Bar Chart
#     pdf.set_font("Arial", "B", 14)
#     pdf.cell(0, 10, "1. Critical Issue Breakdown (LLM Categorization)", 0, 1, 'L')
    
#     bar_chart_path = create_bar_chart(chart_data, start_date_dt, end_date_dt)
#     pdf.image(bar_chart_path, x=15, y=pdf.get_y(), w=180)
#     pdf.ln(100)

#     # --- Page 2: Visualizing Trends and User Voice ---
#     pdf.add_page()
#     pdf.set_font("Arial", "B", 14)
#     pdf.cell(0, 10, "2. Sentiment Trends and User Voice", 0, 1, 'L')
    
#     # Generate and embed Sentiment Trend Chart
#     trend_chart_path = create_sentiment_trend_chart(df_all, start_date_dt, end_date_dt, "trend_chart.png")
#     pdf.image(trend_chart_path, x=15, w=180)
#     pdf.ln(5) 
    
#     # Generate and embed Star Distribution Chart (Needs all data, not just critical)
#     star_chart_path = create_star_distribution_chart(df_all, "star_distribution.png")
#     pdf.image(star_chart_path, x=15, w=90) 

#     # Generate and embed Word Cloud (Focus on Positive keywords)
#     wordcloud_path = create_word_cloud_chart(df_all, "Positive", "positive_wordcloud.png")
#     pdf.image(wordcloud_path, x=105, y=pdf.get_y()-90, w=90)
#     pdf.ln(10)
    
#     # Final cleanup of all temporary images
#     os.remove(bar_chart_path)
#     os.remove(trend_chart_path)
#     os.remove(star_chart_path)
#     os.remove(wordcloud_path)

#     # Define dynamic output file name
#     pdf_output_name = f'Blinkit_Product_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
#     pdf.output(pdf_output_name, 'F')
    
#     return pdf_output_name

# # ========================================================
# # 4. MAIN EXECUTION FLOW (Accepts Command-Line Arguments)
# # ========================================================

# def run_report_pipeline(start_date_str, end_date_str):
#     global start_date_dt, end_date_dt
    
#     try:
#         # Streamlit passes YYYY-MM-DD; we parse that format
#         start_date_dt = datetime.strptime(start_date_str, '%Y-%m-%d')
#         end_date_dt = datetime.strptime(end_date_str, '%Y-%m-%d')
#         date_range_str = f'{start_date_dt.strftime("%d/%m/%y")} to {end_date_dt.strftime("%d/%m/%y")}'
        
#         df_all = pd.read_csv(INPUT_FILE)
#         df_all['Review Date'] = pd.to_datetime(df_all['Review Date'])

#         # Filter for the date range AND problem sentiments
#         critical_df = df_all[
#             (df_all['Review Date'] >= start_date_dt) & 
#             (df_all['Review Date'] <= end_date_dt) & 
#             (df_all['Sentiment_Label'].isin(['Negative', 'Neutral']))
#         ]
        
#         if critical_df.empty:
#             print("🛑 No critical reviews found for the specified date range. Report aborted.")
#             sys.exit(0) # Exit cleanly if no reviews were found

#         reviews_for_llm = critical_df['Review Content'].tolist()
#         print(f"✅ Filtered {len(critical_df)} critical reviews for LLM analysis.")

#     except Exception as e:
#         print(f"Error during data loading or date filtering: {e}. Ensure CSV columns are correct.")
#         sys.exit(1)


#     # --- LLM ASPECT-BASED ANALYSIS & RECOMMENDATION ---
#     print(f"🧠 Sending {len(reviews_for_llm)} reviews to Ollama ({OLLAMA_MODEL}) for categorization...")
#     category_counts, recommendations_text = llm_categorize_and_recommend(reviews_for_llm)

#     # --- PDF Output ---
#     print("📊 Generating charts and compiling final PDF report...")
#     pdf_file = generate_pdf_report(recommendations_text, category_counts, date_range_str, df_all)
    
#     print(f"\n✨ SUCCESS! PDF Report generated: {pdf_file}")


# if __name__ == "__main__":
#     if len(sys.argv) != 3:
#         print("Error: This script requires two date arguments (Start Date and End Date).")
#         sys.exit(1)
        
#     start_date_str = sys.argv[1]
#     end_date_str = sys.argv[2]
    
#     # Check Ollama status before spending time on analysis
#     try:
#         ollama.list() 
#     except Exception:
#         print("🚨 Ollama connection failed. Ensure the Ollama server is running (run 'ollama serve' in a separate terminal).")
#         sys.exit(1)

#     run_report_pipeline(start_date_str, end_date_str)


































import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF
from datetime import datetime
import os
import sys
import ollama
import json
from wordcloud import WordCloud, STOPWORDS
import io 

# --- CONFIGURATION ---
OLLAMA_MODEL = 'llama3'  # Ensure this model is pulled and running in Ollama
CRITICAL_CATEGORIES = ["Delivery Speed", "Product Quality (Freshness)", "App Bugs/UI", 
                       "Pricing/Promotions", "Customer Service/Refunds", "Policy/Other"]
INPUT_FILE = 'blinkit_reviews_with_sentiment.csv'
TEMP_CHART_FILE = 'temp_report_chart.png' 



def llm_categorize_and_recommend(reviews_list):
    """Uses Ollama to categorize reviews and synthesize recommendations."""
    
    reviews_text = "\n---\n".join(reviews_list)
    
    category_prompt = f"""
    You are an expert data analyst. Your task is to read a batch of negative customer reviews and assign each review to ONE of the following categories: {CRITICAL_CATEGORIES}.

    Count the total number of reviews assigned to each category.

    RULES:
    1. Only use the categories provided.
    2. Output ONLY a clean JSON object with the category names as keys and the counts as integer values. Do not include any other text, explanation, or markdown formatting outside the JSON object.

    REVIEWS:
    ---
    {reviews_text}
    ---
    """
    
    try:
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=category_prompt,
            format='json'
        )
        
        raw_json_response = response['response']
        print("\n--- RAW OLLAMA CATEGORIZATION JSON ---")
        print(raw_json_response)
        print("--------------------------------------")
        
        category_counts_raw = json.loads(raw_json_response)
        
        category_counts = {
            k: int(v) if str(v).isdigit() else 0 
            for k, v in category_counts_raw.items()
        }
        
    except Exception as e:
        print(f"⚠️ Error in LLM Categorization: {e}. Using zero fallback counts.")
        category_counts = {cat: 0 for cat in CRITICAL_CATEGORIES}


    # 3. PROMPT: Recommendation Generation (Synthesis)
    recommendation_prompt = f"""
    You are a Senior Product Manager at Blinkit. I have categorized the recent critical customer complaints.

    The counts per category are: {json.dumps(category_counts)}.

    Based on the highest volume complaints, provide an Executive Summary and 3 highly specific, actionable recommendations (with an estimated 'Action Owner') that the product and operations teams can implement immediately.

    Format the summary and recommendations using Markdown.
    """
    
    try:
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=recommendation_prompt
        )
        recommendation_text = response['response']
    except Exception as e:
        recommendation_text = f"Error generating recommendations: {e}"

    return category_counts, recommendation_text


def create_star_distribution_chart(df, path):
    """Creates a Pie Chart showing the distribution of Star Ratings."""
    rating_counts = df['Star Rating'].value_counts().sort_index()
    
    plt.figure(figsize=(8, 8))
    colors = ['#F44336', '#FF9800', '#FFC107', '#4CAF50', '#8BC34A'] 
    
    plt.pie(rating_counts, 
            labels=[f'{r} Star ({c})' for r, c in rating_counts.items()], 
            autopct='%1.1f%%', 
            startangle=90, 
            colors=colors)
    plt.title('Overall Star Rating Distribution')
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

def create_sentiment_trend_chart(df, start_date, end_date, path):
    """Creates a Line Chart showing average daily sentiment over time."""
    
    df['Review Date'] = pd.to_datetime(df['Review Date'])
    
    df_trend = df[(df['Review Date'] >= start_date) & (df['Review Date'] <= end_date)]
    daily_sentiment = df_trend.set_index('Review Date')['Compound_Score'].resample('D').mean().fillna(0)
    
    plt.figure(figsize=(10, 5))
    daily_sentiment.plot(kind='line', color='#007BFF', marker='.', linestyle='-')
    
    plt.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.6)
    plt.title(f'Average Daily Sentiment Trend\n({start_date.strftime("%d/%m/%y")} to {end_date.strftime("%d/%m/%y")})')
    plt.xlabel('Date')
    plt.ylabel('Average Compound Score')
    plt.grid(True, linestyle=':', alpha=0.7)
    
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path

def create_word_cloud_chart(df, sentiment_label, path):
    """Generates a Word Cloud from reviews of a specific sentiment."""
    
    text = " ".join(review for review in df[df['Sentiment_Label'] == sentiment_label]['Review Content'].astype(str))
    
    custom_stopwords = STOPWORDS.union({'app', 'blinkit', 'good', 'great', 'delivery', 'service', 'time', 'product', 'order'})

    wordcloud = WordCloud(width=800, height=400, 
                          background_color="white",
                          stopwords=custom_stopwords, 
                          min_font_size=10).generate(text)
    
    plt.figure(figsize=(10, 5))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis("off")
    plt.title(f"Top Keywords in {sentiment_label} Reviews")
    
    plt.savefig(path, bbox_inches='tight')
    plt.close()
    return path



class PDF(FPDF):
    """Custom FPDF class for report styling."""
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, "Blinkit Customer Insight Report", 0, 1, 'C')
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

# Modified to remove bar_chart dependency
def generate_pdf_report(recommendations_text, date_range_str, df_all):
    """Compiles all charts and text into a final PDF."""
    
    pdf = PDF()
    pdf.add_page()
    
    # --- Page 1: Executive Summary ---
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Analysis Period: {date_range_str}", 0, 1, 'C')
    pdf.ln(5)

    pdf.set_font("Arial", "", 10)
    
    # Add Recommendations Text
    text_to_add = recommendations_text.replace("###", "\n\n") 
    text_to_add = text_to_add.replace("**", "") 
    pdf.multi_cell(0, 5, text_to_add)
    pdf.ln(10)
    
    # --- Page 2: Visualizing Trends and User Voice ---
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Visualization of Sentiment Trends and User Voice", 0, 1, 'L')
    pdf.ln(2)
    
    # Generate and embed Sentiment Trend Chart
    trend_chart_path = create_sentiment_trend_chart(df_all, start_date_dt, end_date_dt, "trend_chart.png")
    pdf.image(trend_chart_path, x=15, w=180)
    pdf.ln(5) 
    
    # Generate and embed Star Distribution Chart (Needs all data, not just critical)
    star_chart_path = create_star_distribution_chart(df_all, "star_distribution.png")
    pdf.image(star_chart_path, x=15, w=90) 

    # Generate and embed Word Cloud (Focus on Positive keywords)
    wordcloud_path = create_word_cloud_chart(df_all, "Positive", "positive_wordcloud.png")
    pdf.image(wordcloud_path, x=105, y=pdf.get_y()-90, w=90)
    pdf.ln(10)
    
    # Final cleanup of all temporary images
    os.remove(trend_chart_path)
    os.remove(star_chart_path)
    os.remove(wordcloud_path)

    # Define dynamic output file name
    pdf_output_name = f'Blinkit_Product_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    pdf.output(pdf_output_name, 'F')
    
    return pdf_output_name

# ========================================================
# 4. MAIN EXECUTION FLOW (Accepts Command-Line Arguments)


def run_report_pipeline(start_date_str, end_date_str):
    global start_date_dt, end_date_dt
    
    try:
        # Streamlit passes YYYY-MM-DD; we parse that format
        start_date_dt = datetime.strptime(start_date_str, '%Y-%m-%d')
        end_date_dt = datetime.strptime(end_date_str, '%Y-%m-%d')
        date_range_str = f'{start_date_dt.strftime("%d/%m/%y")} to {end_date_dt.strftime("%d/%m/%y")}'
        
        df_all = pd.read_csv(INPUT_FILE)
        df_all['Review Date'] = pd.to_datetime(df_all['Review Date'])

        # Filter for the date range AND problem sentiments
        critical_df = df_all[
            (df_all['Review Date'] >= start_date_dt) & 
            (df_all['Review Date'] <= end_date_dt) & 
            (df_all['Sentiment_Label'].isin(['Negative', 'Neutral']))
        ]
        
        if critical_df.empty:
            print("🛑 No critical reviews found for the specified date range. Report aborted.")
            sys.exit(0)

        reviews_for_llm = critical_df['Review Content'].tolist()
        print(f"✅ Filtered {len(critical_df)} critical reviews for LLM analysis.")

    except Exception as e:
        print(f"Error during data loading or date filtering: {e}. Check {INPUT_FILE} integrity.")
        sys.exit(1)


    # --- LLM ASPECT-BASED ANALYSIS & RECOMMENDATION ---
    print(f"🧠 Sending {len(reviews_for_llm)} reviews to Ollama ({OLLAMA_MODEL}) for categorization...")
    category_counts, recommendations_text = llm_categorize_and_recommend(reviews_for_llm)
    
    # Print LLM counts to console (even if not charted)
    print("\n--- LLM CATEGORY COUNTS (Used for Recommendations) ---")
    print(json.dumps(category_counts, indent=2))
    print("-----------------------------------------------------")


    # --- PDF Output ---
    print("📄 Compiling final PDF report with 3 charts...")
    # NOTE: The category_counts are still used to formulate the recommendation text.
    pdf_file = generate_pdf_report(recommendations_text, date_range_str, df_all)
    
    print(f"\n✨ SUCCESS! PDF Report generated: {pdf_file}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Error: This script requires two date arguments (Start Date and End Date).")
        sys.exit(1)
        
    start_date_str = sys.argv[1]
    end_date_str = sys.argv[2]
    
    # Check Ollama status
    try:
        ollama.list() 
    except Exception:
        print("🚨 Ollama connection failed. Ensure the Ollama server is running (run 'ollama serve' in a separate terminal).")
        sys.exit(1)

    run_report_pipeline(start_date_str, end_date_str)
























#htmlcssflask


# import pandas as pd
# import matplotlib.pyplot as plt
# from fpdf import FPDF
# from datetime import datetime
# import os
# import sys
# import ollama
# import json
# from wordcloud import WordCloud, STOPWORDS
# from subprocess import TimeoutExpired

# # --- CONFIGURATION ---
# OLLAMA_MODEL = 'llama3'  # Ensure this model is pulled and running in Ollama
# CRITICAL_CATEGORIES = ["Delivery Speed", "Product Quality (Freshness)", "App Bugs/UI", 
#                        "Pricing/Promotions", "Customer Service/Refunds", "Policy/Other"]
# INPUT_FILE = 'blinkit_reviews_with_sentiment.csv'

# # Note: TEMP_CHART_FILE is defined here for local saving of charts before PDF compilation
# TEMP_CHART_FILE = 'temp_report_chart.png' 

# # ========================================================
# # 1. LLM COMMUNICATION AND ANALYSIS
# # ========================================================

# def llm_categorize_and_recommend(reviews_list):
#     """Uses Ollama to categorize reviews and synthesize recommendations."""
    
#     reviews_text = "\n---\n".join(reviews_list)
    
#     # 1. PROMPT: Categorization (Requesting Structured JSON)
#     category_prompt = f"""
#     You are an expert data analyst. Your task is to read a batch of negative customer reviews and assign each review to ONE of the following categories: {CRITICAL_CATEGORIES}.

#     Count the total number of reviews assigned to each category.

#     RULES:
#     1. Only use the categories provided.
#     2. Output ONLY a clean JSON object with the category names as keys and the counts as integer values. Do not include any other text, explanation, or markdown formatting outside the JSON object.

#     REVIEWS:
#     ---
#     {reviews_text}
#     ---
#     """
    
#     # 2. Ollama Call for Categorization
#     try:
#         response = ollama.generate(
#             model=OLLAMA_MODEL,
#             prompt=category_prompt,
#             format='json'  # Request JSON output
#         )
        
#         raw_json_response = response['response']
#         # The raw JSON print is kept here for debugging in the Flask terminal
#         print("\n--- RAW OLLAMA CATEGORIZATION JSON ---")
#         print(raw_json_response)
#         print("--------------------------------------")
        
#         category_counts_raw = json.loads(raw_json_response)
        
#         # FIX: Robustly ensure all values are integers for plotting/filtering
#         category_counts = {
#             k: int(v) if str(v).isdigit() else 0 
#             for k, v in category_counts_raw.items()
#         }
        
#     except Exception as e:
#         print(f"⚠️ Error in LLM Categorization: {e}. Using zero fallback counts.")
#         category_counts = {cat: 0 for cat in CRITICAL_CATEGORIES}


#     # 3. PROMPT: Recommendation Generation (Synthesis)
#     recommendation_prompt = f"""
#     You are a Senior Product Manager at Blinkit. I have categorized the recent critical customer complaints.

#     The counts per category are: {json.dumps(category_counts)}.

#     Based on the highest volume complaints, provide an Executive Summary and 3 highly specific, actionable recommendations (with an estimated 'Action Owner') that the product and operations teams can implement immediately.

#     Format the summary and recommendations using Markdown.
#     """
    
#     # 4. Ollama Call for Recommendation Text
#     try:
#         response = ollama.generate(
#             model=OLLAMA_MODEL,
#             prompt=recommendation_prompt
#         )
#         recommendation_text = response['response']
#     except Exception as e:
#         recommendation_text = f"Error generating recommendations: {e}"

#     return category_counts, recommendation_text


# # ========================================================
# # 2. VISUALIZATION FUNCTIONS
# # ========================================================

# # The following visualization functions use the global TEMP_CHART_FILE 
# # for temporary local saving, which is cleaned up by generate_pdf_report.

# def create_bar_chart(category_counts, start_date, end_date):
#     """Creates a Matplotlib bar chart."""
    
#     category_data = {k: v for k, v in category_counts.items() if v > 0}
    
#     if not category_data:
#         category_data = {"No Critical Issues Detected": 0}
    
#     categories, counts = zip(*sorted(category_data.items(), key=lambda x: x[1], reverse=True))

#     plt.figure(figsize=(10, 6))
#     ax = plt.gca() 

#     plt.barh(categories, counts, color='#FF6347') 
    
#     for index, value in enumerate(counts):
#         if value > 0:
#              plt.text(value, index, f' {value}')
        
#     plt.xlabel('Total Negative Reviews Count')
#     plt.title(f'Negative Review Breakdown by Category\n{start_date.strftime("%d/%m/%y")} - {end_date.strftime("%d/%m/%y")}')
    
#     ax.spines['right'].set_visible(False)
#     ax.spines['top'].set_visible(False)
    
#     plt.savefig('bar_chart_temp.png', bbox_inches='tight') # Use unique temp name
#     plt.close()
#     return 'bar_chart_temp.png'

# def create_star_distribution_chart(df, path):
#     """Creates a Pie Chart showing the distribution of Star Ratings."""
#     rating_counts = df['Star Rating'].value_counts().sort_index()
    
#     plt.figure(figsize=(8, 8))
#     colors = ['#F44336', '#FF9800', '#FFC107', '#4CAF50', '#8BC34A'] 
    
#     plt.pie(rating_counts, 
#             labels=[f'{r} Star ({c})' for r, c in rating_counts.items()], 
#             autopct='%1.1f%%', 
#             startangle=90, 
#             colors=colors)
#     plt.title('Overall Star Rating Distribution')
#     plt.savefig(path, bbox_inches='tight')
#     plt.close()
#     return path

# def create_sentiment_trend_chart(df, start_date, end_date, path):
#     """Creates a Line Chart showing average daily sentiment over time."""
    
#     df['Review Date'] = pd.to_datetime(df['Review Date'])
    
#     df_trend = df[(df['Review Date'] >= start_date) & (df['Review Date'] <= end_date)]
#     daily_sentiment = df_trend.set_index('Review Date')['Compound_Score'].resample('D').mean().fillna(0)
    
#     plt.figure(figsize=(10, 5))
#     daily_sentiment.plot(kind='line', color='#007BFF', marker='.', linestyle='-')
    
#     plt.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.6)
#     plt.title(f'Average Daily Sentiment Trend\n({start_date.strftime("%d/%m/%y")} to {end_date.strftime("%d/%m/%y")})')
#     plt.xlabel('Date')
#     plt.ylabel('Average Compound Score')
#     plt.grid(True, linestyle=':', alpha=0.7)
    
#     plt.savefig(path, bbox_inches='tight')
#     plt.close()
#     return path

# def create_word_cloud_chart(df, sentiment_label, path):
#     """Generates a Word Cloud from reviews of a specific sentiment."""
    
#     text = " ".join(review for review in df[df['Sentiment_Label'] == sentiment_label]['Review Content'].astype(str))
    
#     custom_stopwords = STOPWORDS.union({'app', 'blinkit', 'good', 'great', 'delivery', 'service', 'time', 'product', 'order'})

#     wordcloud = WordCloud(width=800, height=400, 
#                           background_color="white",
#                           stopwords=custom_stopwords, 
#                           min_font_size=10).generate(text)
    
#     plt.figure(figsize=(10, 5))
#     plt.imshow(wordcloud, interpolation='bilinear')
#     plt.axis("off")
#     plt.title(f"Top Keywords in {sentiment_label} Reviews")
    
#     plt.savefig(path, bbox_inches='tight')
#     plt.close()
#     return path


# # ========================================================
# # 3. PDF COMPILATION FUNCTION
# # ========================================================

# class PDF(FPDF):
#     """Custom FPDF class for report styling."""
#     def header(self):
#         self.set_font('Arial', 'B', 16)
#         self.cell(0, 10, "Blinkit Customer Insight Report", 0, 1, 'C')
#     def footer(self):
#         self.set_y(-15)
#         self.set_font('Arial', 'I', 8)
#         self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

# # Modified: Accepts the directory to save the final PDF
# def generate_pdf_report(recommendations_text, category_counts, date_range_str, df_all, report_dir):
#     """Compiles all charts and text into a final PDF."""
    
#     pdf = PDF()
#     pdf.add_page()
    
#     # Define paths for temporary chart files in the script's working directory
#     temp_files = {
#         'bar': create_bar_chart(category_counts, start_date_dt, end_date_dt),
#         'trend': create_sentiment_trend_chart(df_all, start_date_dt, end_date_dt, "trend_chart.png"),
#         'star': create_star_distribution_chart(df_all, "star_distribution.png"),
#         'wordcloud': create_word_cloud_chart(df_all, "Positive", "positive_wordcloud.png")
#     }

#     # --- Page 1: Executive Summary & Bar Chart ---
#     pdf.set_font("Arial", "", 12)
#     pdf.cell(0, 8, f"Analysis Period: {date_range_str}", 0, 1, 'C')
#     pdf.ln(5)

#     pdf.set_font("Arial", "", 10)
    
#     text_to_add = recommendations_text.replace("###", "\n\n") 
#     text_to_add = text_to_add.replace("**", "") 
#     pdf.multi_cell(0, 5, text_to_add)
#     pdf.ln(10)
    
#     # Add Bar Chart
#     pdf.set_font("Arial", "B", 14)
#     pdf.cell(0, 10, "1. Critical Issue Breakdown (LLM Categorization)", 0, 1, 'L')
#     pdf.image(temp_files['bar'], x=15, y=pdf.get_y(), w=180)
#     pdf.ln(100)

#     # --- Page 2: Visualizing Trends and User Voice ---
#     pdf.add_page()
#     pdf.set_font("Arial", "B", 14)
#     pdf.cell(0, 10, "2. Sentiment Trends and User Voice", 0, 1, 'L')
#     pdf.ln(2)
    
#     # Trend Chart
#     pdf.image(temp_files['trend'], x=15, w=180)
#     pdf.ln(5) 
    
#     # Star Distribution Chart
#     pdf.image(temp_files['star'], x=15, w=90) 

#     # Word Cloud
#     pdf.image(temp_files['wordcloud'], x=105, y=pdf.get_y()-90, w=90)
#     pdf.ln(10)
    
#     # Final cleanup of all temporary chart images created in the local directory
#     for f in temp_files.values():
#         if os.path.exists(f):
#             os.remove(f)

#     # Define dynamic output file name in the specified report_dir (Flask's REPORTS_DIR)
#     pdf_output_name = f'Blinkit_Product_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
#     final_pdf_path = os.path.join(report_dir, pdf_output_name) # SAVE TO THE PASSED DIRECTORY
    
#     pdf.output(final_pdf_path, 'F')
    
#     return final_pdf_path # Return the ABSOLUTE path for Flask to find


# # ========================================================
# # 4. MAIN EXECUTION FLOW (Accepts Command-Line Arguments)
# # ========================================================

# def run_report_pipeline(start_date_str, end_date_str, report_dir):
#     """
#     Main function executed by the Flask subprocess. 
#     Accepts start date, end date, and the absolute directory path to save the PDF.
#     """
#     global start_date_dt, end_date_dt
    
#     try:
#         # Date parsing
#         start_date_dt = datetime.strptime(start_date_str, '%Y-%m-%d')
#         end_date_dt = datetime.strptime(end_date_str, '%Y-%m-%d')
#         date_range_str = f'{start_date_dt.strftime("%d/%m/%y")} to {end_date_dt.strftime("%d/%m/%y")}'
        
#         # Load data
#         df_all = pd.read_csv(INPUT_FILE)
#         df_all['Review Date'] = pd.to_datetime(df_all['Review Date'])

#         # Filter data
#         critical_df = df_all[
#             (df_all['Review Date'] >= start_date_dt) & 
#             (df_all['Review Date'] <= end_date_dt) & 
#             (df_all['Sentiment_Label'].isin(['Negative', 'Neutral']))
#         ]
        
#         if critical_df.empty:
#             print("🛑 No critical reviews found for the specified date range. Report aborted.")
#             sys.exit(0)

#         reviews_for_llm = critical_df['Review Content'].tolist()
#         print(f"✅ Filtered {len(critical_df)} critical reviews for LLM analysis.")

#     except Exception as e:
#         print(f"Error during data loading or date filtering: {e}. Check {INPUT_FILE} integrity.")
#         sys.exit(1)


#     # --- LLM ASPECT-BASED ANALYSIS & RECOMMENDATION ---
#     print(f"🧠 Sending {len(reviews_for_llm)} reviews to Ollama ({OLLAMA_MODEL}) for categorization...")
#     category_counts, recommendations_text = llm_categorize_and_recommend(reviews_for_llm)
    
#     print("\n--- LLM CATEGORY COUNTS (Used for Recommendations) ---")
#     print(json.dumps(category_counts, indent=2))
#     print("-----------------------------------------------------")


#     # --- PDF Output ---
#     print("📄 Compiling final PDF report with 4 charts...")
#     # PASS the absolute directory path to the generator
#     pdf_file_path = generate_pdf_report(recommendations_text, category_counts, date_range_str, df_all, report_dir)
    
#     # CRITICAL: Print the absolute path so Flask can capture it
#     print(f"\n✨ SUCCESS! PDF Report generated: {pdf_file_path}")


# if __name__ == "__main__":
#     # The script must receive 3 arguments: [script_name, start_date, end_date, reports_dir]
#     if len(sys.argv) != 4:
#         print("Error: This script requires exactly 3 arguments (Start Date, End Date, and Absolute Report Directory).")
#         sys.exit(1)
        
#     start_date_str = sys.argv[1]
#     end_date_str = sys.argv[2]
#     report_dir_arg = sys.argv[3] # The directory path passed from Flask
    
#     # Check Ollama status
#     try:
#         ollama.list() 
#     except Exception:
#         print("🚨 Ollama connection failed. Ensure the Ollama server is running (run 'ollama serve' in a separate terminal).")
#         sys.exit(1)

#     run_report_pipeline(start_date_str, end_date_str, report_dir_arg)