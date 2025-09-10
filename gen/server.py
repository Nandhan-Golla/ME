# app.py

import os
import requests
import py3Dmol
import dotenv
from flask import Flask, jsonify, make_response, send_from_directory
from flask_cors import CORS
import sys
import random # --- ADDED: Import the random library ---

# --- Part 1: Protein Generation Logic ---

dotenv.load_dotenv()

API_URL = "https://health.api.nvidia.com/v1/biology/nvidia/esmfold"
API_KEY = os.environ.get("NAPI_KEY")
PUBLIC_DIR = "public"

# --- NEW: Function to generate a random amino acid sequence ---
def generate_random_sequence(length=160):
    """Generates a random amino acid sequence from a predefined pool."""
    # A base pool of 15 common amino acid single-letter codes
    amino_acid_pool = ['A', 'R', 'N', 'D', 'C', 'Q', 'E', 'G', 'H', 'I', 'L', 'K', 'M', 'F', 'P']
    
    # Generate a random sequence by choosing from the pool 'length' times
    sequence = "".join(random.choices(amino_acid_pool, k=length))
    print(f"--> Generated new random sequence: {sequence[:40]}...")
    return sequence

def fetch_pdb(sequence: str):
    """Fetch PDB structure from NVIDIA ESMFold API for a given sequence."""
    if not API_KEY:
        raise ValueError("API key 'NAPI_KEY' not found. Please set it in your .env file.")

    headers = {"Authorization": f"Bearer {API_KEY}", "accept": "application/json"}
    payload = {"sequence": sequence}
    print("--> Fetching PDB data from NVIDIA ESMFold API...")
    
    response = requests.post(API_URL, headers=headers, json=payload)
    response.raise_for_status() 
    
    data = response.json()
    pdb_string = data.get("pdbs", [""])[0]
    if not pdb_string:
        raise ValueError("No PDB string found in API response.")
    
    print("--> ✅ PDB data fetched successfully.")
    return pdb_string

def generate_html_viewer(pdb_string: str, output_file: str):
    """Generate and save the py3Dmol HTML file."""
    print(f"--> Generating HTML viewer to {output_file}...")
    view = py3Dmol.view(width=800, height=600)
    view.addModel(pdb_string, "pdb")
    view.setStyle({"cartoon": {"color": "spectrum"}})
    view.zoomTo()
    html_content = view._make_html()
    
    if not os.path.exists(PUBLIC_DIR):
        os.makedirs(PUBLIC_DIR)
        
    full_path = os.path.join(PUBLIC_DIR, output_file)
    with open(full_path, "w") as f:
        f.write(html_content)
    print(f"--> ✅ Protein viewer saved successfully.")


# --- Part 2: Flask Server Logic ---

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    """Provides a simple HTML status page to confirm the server is running."""
    html_content = """
    <!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>API Status</title><style>body{font-family:sans-serif;background-color:#111827;color:#d1d5db;display:flex;justify-content:center;align-items:center;height:100vh;margin:0;}.container{text-align:center;padding:40px;border-radius:12px;background-color:#1f2937;border:1px solid #374151;}h1{color:#4ade80;margin-top:0;}p{color:#9ca3af;}code{background-color:#374151;padding:2px 6px;border-radius:4px;color:#e5e7eb;}</style></head><body><div class="container"><h1>✅ API Server is Running</h1><p>The backend is ready to receive requests.</p><p>Send POST to <code>/api/render-protein</code> to generate a viewer.</p></div></body></html>
    """
    return make_response(html_content, 200)

@app.route('/viewer')
def serve_viewer():
    """This endpoint directly serves the generated HTML file."""
    try:
        return send_from_directory(PUBLIC_DIR, 'protein_viewer.html')
    except FileNotFoundError:
        return "Error: protein_viewer.html not found. Please render it first.", 404

@app.route('/api/render-protein', methods=['POST'])
def render_protein_endpoint():
    """API endpoint that triggers the protein generation process with a new sequence each time."""
    print("\nReceived request to render protein...")
    try:
        # --- EDITED: Generate a new random sequence for this request ---
        new_sequence = generate_random_sequence()
        
        pdb_data = fetch_pdb(new_sequence)
        generate_html_viewer(pdb_data, "protein_viewer.html")
        
        return jsonify({
            "message": "Protein viewer generated successfully!",
            "viewer_path": "/viewer"
        }), 200

    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred: {http_err}", file=sys.stderr)
        return jsonify({"message": f"Failed to fetch data from NVIDIA API: {http_err.response.status_code}", "error": str(http_err)}), 500
    except Exception as e:
        print(f"An error occurred: {e}", file=sys.stderr)
        return jsonify({"message": "An error occurred during generation.", "error": str(e)}), 500

if __name__ == '__main__':
    print("Starting Flask server on http://localhost:5001")
    app.run(debug=True, port=5007)

