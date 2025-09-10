import os
import requests
import py3Dmol
import dotenv

dotenv.load_dotenv()

# NVIDIA ESMFold endpoint
API_URL = "https://health.api.nvidia.com/v1/biology/nvidia/esmfold"
API_KEY = os.environ.get("NAPI_KEY")  # make sure you set this in your env

# Example amino acid sequence (replace with dynamic fetching if needed)
SEQUENCE = "MGSSHHHHHHSSGLVPRGSHMASMTGGQQMGRDLYDDDDKDRWGSMVSEGEWQLVLHVWAKVEADVAGHGQDILIRLFKSHPETLEKFDKFKHLKSEDEMKASEDLKKHGATVLTALGGILKKKGHHGSEAFRLLMKYVAGG"


def fetch_pdb(sequence: str, output_file: str = "protein_output.pdb"):
    """Fetch PDB structure from NVIDIA ESMFold API and save it."""
    headers = {"Authorization": f"Bearer {API_KEY}", "accept": "application/json"}
    payload = {"sequence": sequence}

    response = requests.post(API_URL, headers=headers, json=payload)
    response.raise_for_status()
    data = response.json()

    # PDB string is under 'pdbs'
    pdb_string = data.get("pdbs", [""])[0]
    if not pdb_string:
        raise ValueError("No PDB string found in API response.")

    # Save PDB file
    with open(output_file, "w") as f:
        f.write(pdb_string)
    print(f"✅ Saved PDB to {output_file}")
    return pdb_string


def generate_html_viewer(pdb_string: str, output_file: str = "protein_viewer.html"):
    """Generate an HTML file with py3Dmol viewer."""
    view = py3Dmol.view(width=600, height=400)
    view.addModel(pdb_string, "pdb")
    view.setStyle({"cartoon": {"color": "spectrum"}})
    view.zoomTo()

    html = view._make_html()
    with open(output_file, "w") as f:
        f.write(html)
    print(f"✅ Protein viewer saved to {output_file}")


if __name__ == "__main__":
    pdb_string = fetch_pdb(SEQUENCE)
    generate_html_viewer(pdb_string)
