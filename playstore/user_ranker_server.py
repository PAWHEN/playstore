import pandas as pd
from flask import Flask, request, render_template, flash, redirect, url_for
import ollama
import json
import os
import sys

# --- FLASK SETUP ---
app = Flask(__name__)
app.secret_key = 'ranking_server_key'
app.config['JSON_SORT_KEYS'] = False 
# NOTE: Running on port 5001 to avoid conflict with the Business Report server (5000)

# --- CONFIGURATION ---
SCORECARD_FILE = 'comparison_scorecard.csv'
OLLAMA_MODEL = 'llama3' 

# List of normalized metric columns available in the CSV
METRIC_COLUMNS = [
    'Delivery Reliability', 
    'Product Quality', 
    'Pricing Value', 
    'App Stability', 
    'Customer Support', 
    'Overall Positivity'
]



# ========================================================
# LLM HELPER FUNCTIONS
# ========================================================

def llm_map_priority(user_input):
    """Uses Ollama to map the user's sentence to the most relevant metric column."""
    
    mapping_prompt = f"""
    You are an AI assistant specialized in quick-commerce customer review data.
    The user will provide a priority (e.g., 'I need cheap delivery').
    Your task is to identify the SINGLE BEST matching metric from the list below.

    METRICS: {METRIC_COLUMNS}

    Output ONLY the exact metric name (string) that best matches the user's need. 
    Do not add any explanations, quotes, or formatting.

    User Input: "{user_input}"
    """
    
    try:
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=mapping_prompt,
            options={'temperature': 0.0} 
        )
        
        mapped_metric = response['response'].strip()
        
        if mapped_metric in METRIC_COLUMNS:
            return mapped_metric
        else:
            print(f"⚠️ LLM returned unmapped metric: {mapped_metric}. Falling back to Overall Positivity.")
            return 'Overall Positivity' 
            
    except Exception as e:
        print(f"⚠️ Ollama Mapping Error: {e}")
        # If Ollama fails (e.g., server down), use a safe default
        return 'Overall Positivity'

def llm_generate_ranking_report(ranking_data, metric_name, user_input):
    """Uses Ollama to generate a ranked list and justification paragraph."""
    
    data_text = ranking_data.to_string(index=False)
    
    report_prompt = f"""
    You are a professional retail and logistics analyst. A user with the priority: "{user_input}" 
    has asked for a recommendation.

    Based on the following normalized performance scorecard (0 to 1, where 1 is best):
    {data_text}

    TASK:
    1. Provide a ranked list (Top 3) of the apps based ONLY on the '{metric_name}' score.
    2. Write a single, concise paragraph justifying the ranking. Explain why the top app is superior 
       and why the lowest-ranked app lags behind in this specific area.

    Output the response in plain text using Markdown formatting.
    """
    
    try:
        response = ollama.generate(
            model=OLLAMA_MODEL,
            prompt=report_prompt
        )
        return response['response']
        
    except Exception as e:
        return f"Error generating LLM ranking report: {e}"




# ========================================================
# FLASK ROUTES
# ========================================================

@app.route('/rank', methods=['POST'])
def rank_apps():
    user_input = request.form.get('user_priority')
    
    if not user_input:
        flash("Please enter your priority (e.g., 'I need the cheapest app').", 'error')
        return redirect(url_for('index'))

    # Load the structured data
    if not os.path.exists(SCORECARD_FILE):
        flash("Error: Comparison scorecard data not found. Run comparison_engine.py first.", 'error')
        return redirect(url_for('index'))
        
    try:
        scorecard_df = pd.read_csv(SCORECARD_FILE)
    except Exception as e:
        flash(f"Error reading scorecard CSV: {e}", 'error')
        return redirect(url_for('index'))
    
    # 1. LLM maps the user input to a metric
    metric_to_rank_by = llm_map_priority(user_input)
    print(f"\n[RANKING] User input '{user_input}' mapped to metric: '{metric_to_rank_by}'")
    
    # 2. Python sorts the data based on the identified metric
    ranked_df = scorecard_df.sort_values(by=metric_to_rank_by, ascending=False).round(3)
    
    # 3. LLM generates the report text
    ranking_report = llm_generate_ranking_report(ranked_df, metric_to_rank_by, user_input)
    
    # Render the results page
    return render_template(
        'user_ranker_index.html',
        ranking_report=ranking_report,
        user_input=user_input,
        metric_used=metric_to_rank_by,
        scorecard_html=ranked_df.to_html(classes='table table-striped') # Display full scorecard
    )

# The default route for the user interface
@app.route('/', methods=['GET'])
def index():
    # If the scorecard exists, try to load it for display
    scorecard_html = "No scorecard found. Run comparison_engine.py first."
    if os.path.exists(SCORECARD_FILE):
        try:
            scorecard_df = pd.read_csv(SCORECARD_FILE)
            scorecard_html = scorecard_df.to_html(classes='table table-striped table-sm')
        except Exception:
            scorecard_html = "Error loading scorecard content."

    return render_template(
        'user_ranker_index.html',
        ranking_report=None,
        scorecard_html=scorecard_html,
        metric_used=None
    )


if __name__ == '__main__':
    # Initial check for Ollama status
    try:
        ollama.list()
        print("\n--- Ollama connection established. ---")
    except Exception:
        print("🚨 Ollama connection failed. Ensure 'ollama serve' is running and 'llama3' is pulled.")
        sys.exit(1)

    print("\n--- Starting User Ranking Server on Port 5001 ---")
    app.run(port=5001, debug=True, threaded=False)