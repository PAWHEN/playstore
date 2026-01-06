from flask import Flask, request, render_template, send_file, redirect, url_for, flash
import subprocess
from subprocess import TimeoutExpired
import os
import re
from datetime import datetime
import sys

app = Flask(__name__)
# Set a secret key for flash messages (MANDATORY for flashing to work)
app.secret_key = 'super_secret_key_for_blinkit' 

# --- CONFIGURATION ---
ANALYZER_SCRIPT = "report_generator.py"
TIMEOUT_SECONDS = 300 # 5 minutes max for Ollama analysis
# Define the ABSOLUTE path where all final reports will be saved.
REPORTS_DIR = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'reports')

# Ensure the reports directory exists (Flask must be able to write here)
if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)

# =======================================================
# FLASK ROUTES
# =======================================================

@app.route('/', methods=['GET'])
def index():
    """Serves the main HTML form."""
    # Note: get_flashed_messages() is called automatically by Jinja2 in index.html
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_reviews():
    """
    Handles the POST request, runs the backend script, 
    and returns the resulting PDF file for download.
    """
    
    start_date_raw = request.form.get('start_date')
    end_date_raw = request.form.get('end_date')

    if not start_date_raw or not end_date_raw:
        flash("Please select both a Start Date and an End Date.", 'error')
        return redirect(url_for('index'))
    
    # Define the full command sequence. We pass 3 arguments:
    # [python_executable, script_path, start_date, end_date, reports_dir_path]
    command = [
        sys.executable,
        ANALYZER_SCRIPT, 
        start_date_raw, 
        end_date_raw,
        REPORTS_DIR
    ]

    try:
        # 1. Execute the analysis script with a timeout
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=TIMEOUT_SECONDS
        )

        # 2. CRITICAL: Extract the full, ABSOLUTE path from the script's success output
        match = re.search(r'PDF Report generated: (.*\.pdf)', result.stdout)

        if match:
            # The script successfully printed the path.
            final_pdf_path = match.group(1).strip()
            final_pdf_name = os.path.basename(final_pdf_path) 

            # Return the PDF file for immediate download
            flash(f"✅ Success! Report '{final_pdf_name}' generated.", 'success')
            # return send_file(
            #     final_pdf_path, 
            #     as_attachment=True, 
            #     download_name=final_pdf_name,
            #     mimetype='application/pdf'
            # )
            # After (The file will attempt to display inline in the browser)
            return send_file(
                final_pdf_path, 
                mimetype='application/pdf'
                )
        else:
            # Analysis finished, but output was malformed (no PDF path found)
            flash("Analysis finished, but PDF path extraction failed. See console output.", 'error')
            print("--- BACKEND STDOUT (for debug) ---")
            print(result.stdout)
            print("----------------------------------")
            return redirect(url_for('index'))

    except TimeoutExpired:
        flash(f"❌ Error: Analysis timed out after {TIMEOUT_SECONDS} seconds. Ollama is too slow.", 'error')
        return redirect(url_for('index'))
    
    except subprocess.CalledProcessError as e:
        # 🟢 FIX: CRASH WAS CAUGHT. PRINTING FULL TRACEBACK NOW.
        flash("❌ Error: Backend script crashed! Check terminal for the full traceback.", 'error')
        print("\n--- BACKEND CRASH TRACEBACK (FROM report_generator.py) ---")
        print(e.stderr) # This prints the error to your console window
        print("----------------------------------------------------------\n")
        return redirect(url_for('index'))
    
    except Exception as e:
        flash(f"An unexpected server error occurred: {e}", 'error')
        return redirect(url_for('index'))

if __name__ == '__main__':
    print(f"Starting Flask server. Reports will be saved to: {REPORTS_DIR}")
    print(f"Access at http://127.0.0.1:5000/")
    app.run(debug=True)