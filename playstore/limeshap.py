import numpy as np
import requests
import json
import shap
# Correct import for LIME text explainer
from lime.lime_text import LimeTextExplainer 

# --- CONFIGURATION ---
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = 'llama3'
CRITICAL_CATEGORIES = [
    "Delivery Speed", "Product Quality (Freshness)", "App Bugs/UI", 
    "Pricing/Promotions", "Customer Service/Refunds", "Policy/Other"
]

# --- 1. THE PREDICTOR FUNCTION (The Bridge) ---
def ollama_predictor_proba(texts):
    """
    Predictor function required by LIME/SHAP. 
    Returns a NumPy array of confidence scores (1.0 for predicted class, 0.0 otherwise).
    """
    results = []
    
    for text in texts:
        # Prompt the LLM for structured JSON output
        prompt = f"""
        You are an expert text classifier. Assign the following review to ONE of these categories: {CRITICAL_CATEGORIES}. 
        Output ONLY a JSON object: {{"category": "YOUR CATEGORY"}}. Do NOT provide any other text.

        REVIEW: "{text}"
        """

        # Call the local Ollama API
        try:
            response = requests.post(
                OLLAMA_URL,
                json={"model": OLLAMA_MODEL, "prompt": prompt, "format": "json", "stream": False},
                timeout=30 
            )
            
            if response.status_code == 200:
                # Need to handle potential extra formatting or incomplete JSON from Ollama
                raw_response = response.json().get('response', '')
                try:
                    # Attempt to clean and load the JSON
                    # Simple regex to extract content inside the first {} block
                    json_match = re.search(r'\{.*?\}', raw_response, re.DOTALL)
                    if json_match:
                        parsed_json = json.loads(json_match.group(0))
                        predicted_category = parsed_json.get('category', 'Policy/Other')
                    else:
                         # Fallback if no valid JSON structure is found
                         predicted_category = 'Policy/Other' 
                except json.JSONDecodeError:
                    predicted_category = 'Policy/Other' # Fallback on JSON error

            else:
                predicted_category = 'Policy/Other' # Fallback on API status error
        
        except Exception:
            predicted_category = 'Policy/Other' # Fallback on connection error

        # Convert the single category output into the required probability array (one-hot encoding)
        proba_array = [0.0] * len(CRITICAL_CATEGORIES)
        try:
            index = CRITICAL_CATEGORIES.index(predicted_category)
            proba_array[index] = 1.0 # Set confidence to 1.0 for the predicted class
        except ValueError:
            pass 
            
        results.append(proba_array)

    return np.array(results)


# --- 2. THE EXECUTION BLOCK ---

# --- LIME INTEGRATION EXAMPLE (Local Explanations) ---

# 1. Instantiate the Explainer
explainer_lime = LimeTextExplainer(class_names=CRITICAL_CATEGORIES)

# 2. Select a Review to Explain
review_text = "The delivery took 5 hours and the customer service chat was completely useless. I will never use Blinkit again."

print("\n--- Running LIME for Local Explanation (Analyzing contribution of words) ---")

# 3. Run the Explainer (LIME perturbs the review 'num_samples' times)
explanation_lime = explainer_lime.explain_instance(
    review_text, 
    classifier_fn=ollama_predictor_proba, 
    num_features=10,          
    num_samples=100           # Start with 100 for fast testing
)

# 4. Get the Top-Predicted Class and Explanation
print(f"Review: {review_text}")
print("\nLIME Explanation (Word Contributions to Prediction):")
for feature, weight in explanation_lime.as_list():
    print(f"  Word: '{feature}' contributed {weight:.4f}")


# -----------------------------------------------------

# --- SHAP INTEGRATION EXAMPLE (Rigorous Explanations) ---

# 1. Select a few background samples
baseline_reviews = np.array([
    "The app is stable, good performance.", 
    "Just a neutral comment.", 
    "Items were correct.",
])

# 2. Create the SHAP Explainer
explainer_shap = shap.Explainer(
    ollama_predictor_proba, 
    baseline_reviews
)

# 3. Select the review(s) to explain
reviews_to_explain_shap = np.array([review_text])

print("\n--- Running SHAP for Rigorous Explanation (May be slow) ---")
# 4. Run SHAP 
shap_values = explainer_shap(reviews_to_explain_shap)

# 5. Accessing Results 
predicted_category_index = np.argmax(shap_values.base_values)
predicted_category_name = CRITICAL_CATEGORIES[predicted_category_index]

print(f"Predicted Category by SHAP Model: {predicted_category_name}")
print("\nSHAP Values (Feature Importance):")

for i, token in enumerate(reviews_to_explain_shap[0].split()):
    shap_value = shap_values.values[0, i, predicted_category_index]
    print(f"  Token: '{token}' | SHAP Value: {shap_value:.4f}")