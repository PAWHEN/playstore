# import streamlit as st
# from datetime import datetime, timedelta
# import subprocess # Used to run your existing Python script
# import os

# # Define the path to your analysis script
# ANALYZER_SCRIPT = "report_generator.py" 
# # Ensure this file is in the same directory as this app.py file

# # --- Helper Function to Run the Backend ---
# # This function executes your report_generator.py script 
# # and passes the user-selected dates as arguments.
# def run_backend_analysis(start_date, end_date):
#     """Executes the report_generator.py script with date arguments."""
    
#     # Format the dates as strings matching the format expected by the backend
#     start_str = start_date.strftime('%d/%m/%y')
#     end_str = end_date.strftime('%d/%m/%y')

#     try:
#         # Use subprocess to run the other Python file
#         # NOTE: If your backend script uses the two global variables 
#         # USER_START_DATE and USER_END_DATE, you may need to modify 
#         # the run_report_pipeline function in report_generator.py to accept arguments.
        
#         # We will assume a small modification to your report_generator.py's
#         # run_report_pipeline to accept dates as arguments:
#         # e.g., run_report_pipeline(start_str, end_str)
        
#         # If the backend is designed to run standalone:
#         # The simplest method is to call it directly and let the user wait:
        
#         st.info(f"Running LLM analysis for {start_str} to {end_str}. This may take a minute...")
        
#         # Using subprocess.run to execute the script
#         result = subprocess.run(
#             ['python', ANALYZER_SCRIPT, start_str, end_str], # Pass dates as command-line arguments
#             capture_output=True, 
#             text=True,
#             check=True # Raise an exception for non-zero exit codes
#         )
        
#         st.success("✅ Analysis Complete! PDF Report Generated.")
#         st.code(result.stdout, language='text') # Show the console output
        
#     except subprocess.CalledProcessError as e:
#         st.error(f"❌ Analysis failed! Error in backend script.")
#         st.code(e.stderr, language='text')
#     except FileNotFoundError:
#         st.error(f"❌ Error: {ANALYZER_SCRIPT} not found.")


# # ========================================================
# # STREAMLIT FRONT-END LAYOUT
# # ========================================================

# st.set_page_config(page_title="Blinkit Review Analysis Dashboard", layout="centered")

# st.title("🛒 Blinkit Review Insights Generator")
# st.markdown("Use the controls below to select a date range and generate a critical product improvement report using your local **Ollama LLM**.")

# # --- Date Input Widgets ---
# col1, col2 = st.columns(2)

# today = datetime.now().date()
# one_month_ago = today - timedelta(days=30)
# default_end = today
# default_start = one_month_ago

# with col1:
#     start_date = st.date_input(
#         "Start Date (DD/MM/YYYY)",
#         value=default_start,
#         min_value=datetime(2020, 1, 1).date(), # Set a reasonable minimum date
#         max_value=today
#     )

# with col2:
#     end_date = st.date_input(
#         "End Date (DD/MM/YYYY)",
#         value=default_end,
#         min_value=start_date, # End date cannot be before start date
#         max_value=today
#     )

# # --- Action Button ---
# st.markdown("---")
# # Use st.button and st.session_state to control execution
# if st.button("🚀 Generate Report (Ollama Analysis)"):
#     # Check if dates are valid before running
#     if start_date > end_date:
#         st.error("❌ The Start Date cannot be after the End Date. Please adjust the selection.")
#     else:
#         # Call the helper function to execute the backend script
#         run_backend_analysis(start_date, end_date)

# st.caption("Note: Ensure your Ollama server is running and the required model (llama3) is pulled.")
































import streamlit as st
from datetime import datetime, timedelta
import subprocess
import os
import re
import sys
from subprocess import TimeoutExpired # CRITICAL NEW IMPORT

# Define the path to your analysis script
ANALYZER_SCRIPT = "report_generator.py" 
# Set a generous timeout (5 minutes = 300 seconds) for Ollama processing
TIMEOUT_SECONDS = 300 

# ========================================================
# Helper Function to Run the Backend
# ========================================================

def run_backend_analysis(start_date, end_date):
    """Executes the report_generator.py script with date arguments."""
    
    start_str = start_date.strftime('%Y-%m-%d')
    end_str = end_date.strftime('%Y-%m-%d')

    # 🟢 CRITICAL FIX: Use st.spinner to show activity during the blocking call
    with st.spinner(f"🧠 Running Ollama analysis for {start_str} to {end_str}... Timeout set at {TIMEOUT_SECONDS} seconds."):
        
        try:
            # --- EXECUTE SUBPROCESS WITH TIMEOUT ---
            result = subprocess.run(
                [sys.executable, ANALYZER_SCRIPT, start_str, end_str],
                capture_output=True, 
                text=True,
                check=True,
                timeout=TIMEOUT_SECONDS # Implements the timeout
            )
            
            # --- FILENAME EXTRACTION ---
            # Search the SUCCESS message printed by report_generator.py for the filename
            match = re.search(r'PDF Report generated: (.*\.pdf)', result.stdout)
            
            if match:
                pdf_filename = match.group(1).strip()
                
                # Store the filename and set success flag in session state
                st.session_state['report_path'] = pdf_filename
                st.session_state['analysis_success'] = True
                st.session_state['analysis_output'] = result.stdout
                
            else:
                st.error("❌ Analysis complete, but could not find the generated PDF filename in the script output.")
                st.code(result.stdout, language='text')
                st.session_state['analysis_success'] = False

        # --- HANDLE TIMEOUT EXCEPTION ---
        except TimeoutExpired:
            st.error(f"❌ **Analysis Timed Out!** The backend script failed to complete within {TIMEOUT_SECONDS} seconds. Ollama may be running too slow or is stuck.")
            st.session_state['analysis_success'] = False
            
        except subprocess.CalledProcessError as e:
            # Failure: The script crashed (e.g., Ollama down, Python error)
            st.error("❌ Analysis failed! The backend script crashed. Check console output for traceback.")
            st.code(e.stderr, language='text')
            st.session_state['analysis_success'] = False
            
        except FileNotFoundError:
            st.error(f"❌ Error: {ANALYZER_SCRIPT} not found. Check your file path.")
            st.session_state['analysis_success'] = False


# ========================================================
# STREAMLIT FRONT-END LAYOUT
# ========================================================

st.set_page_config(page_title="Blinkit Review Analysis Dashboard", layout="centered")

st.title("🛒 Blinkit Review Insights Generator (Ollama Local AI)")
st.markdown("---")

# Initialize session state variables
if 'analysis_success' not in st.session_state:
    st.session_state['analysis_success'] = False
if 'report_path' not in st.session_state:
    st.session_state['report_path'] = None


# --- Input Widgets ---
col1, col2 = st.columns(2)
today = datetime.now().date()
default_start = today - timedelta(days=30) 

with col1:
    start_date = st.date_input("Start Date", value=default_start, max_value=today)

with col2:
    end_date = st.date_input("End Date", value=today, min_value=start_date, max_value=today)


# --- Action Button ---
if st.button("🚀 Generate Report (Ollama Analysis)"):
    if start_date > end_date:
        st.error("❌ The Start Date cannot be after the End Date.")
    else:
        # Clear previous state and run the analysis
        st.session_state['analysis_success'] = False
        st.session_state['report_path'] = None
        run_backend_analysis(start_date, end_date)
        # Force a rerun to display the download button immediately
        st.rerun() 


# --- Conditional Download Link (Displays only on success) ---
if st.session_state['analysis_success'] and st.session_state['report_path']:
    report_file_path = st.session_state['report_path']
    
    try:
        # Read the file in binary mode for download
        with open(report_file_path, "rb") as file:
            st.download_button(
                label="⬇️ Download PDF Report",
                data=file,
                file_name=report_file_path,
                mime="application/pdf",
                help="The PDF contains LLM-generated recommendations and charts."
            )
        st.success(f"File '{report_file_path}' is ready for download.")

    except FileNotFoundError:
        st.error(f"❌ Critical Error: The analysis succeeded, but the file was not found on disk at {report_file_path}. Please check file permissions.")


# --- Optional: Display Backend Output for Debugging ---
if 'analysis_output' in st.session_state:
    with st.expander("Show Backend Console Output"):
        st.code(st.session_state['analysis_output'], language='text')