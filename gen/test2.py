import os
import requests
import logging
import py3Dmol
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(level=logging.INFO)

# Load API key
load_dotenv()
API_KEY = os.environ.get("NVIDIA_API_KEY")
INVOKE_URL = "https://health.api.nvidia.com/v1/biology/meta/esm2-650m"

def fetch_pdb(sequence: str):
    if not API_KEY:
        raise ValueError("❌ NVIDIA API key not configured.")

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }
    payload = {"sequence": sequence}

    response = requests.post(INVOKE_URL, headers=headers, json=payload, timeout=300)
    response.raise_for_status()
    data = response.json()

    logging.info(f"Full API response keys: {list(data.keys())}")

    if "pdbs" in data and isinstance(data["pdbs"], list) and data["pdbs"]:
        return data["pdbs"][0]
    return None

def save_html_view(pdb_text, filename="protein_view.html"):
    """Render and save HTML with 3Dmol viewer"""
    view = py3Dmol.view(width=800, height=600)
    view.addModel(pdb_text, "pdb")
    view.setStyle({"cartoon": {"color": "spectrum"}})
    view.zoomTo()
    html = view._make_html()
    with open(filename, "w") as f:
        f.write(html)
    print(f"🌐 Saved interactive 3D view to {filename}. Open in your browser.")

if __name__ == "__main__":
    seq = "MDILCEENTSL"
    pdb_text = fetch_pdb(seq)

    if pdb_text:
        print("✅ PDB data extracted, length:", len(pdb_text))
        with open("protein.pdb", "w") as f:
            f.write(pdb_text)
        print("💾 Saved as protein.pdb")

        # Save as browser-viewable HTML
        save_html_view(pdb_text)
    else:
        print("❌ No PDB found in response.")
