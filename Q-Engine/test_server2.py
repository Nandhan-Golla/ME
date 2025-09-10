import requests
import py3Dmol
import os
import dotenv

dotenv.load_dotenv()
# --- Part 1: Protein Structure Prediction using NVIDIA BioNeMo ESMFold ---

def predict_protein_structure(api_key, sequence, output_pdb_file):
    """
    Calls the NVIDIA ESMFold API to predict a protein structure.

    Args:
        api_key (str): Your NVIDIA API key.
        sequence (str): The amino acid sequence of the protein.
        output_pdb_file (str): The path to save the resulting PDB file.
    """
    print(f"Predicting structure for sequence: {sequence[:30]}...")

    # The specific API endpoint for ESMFold - This has been updated to the correct function ID.
    invoke_url = "https://api.nvcf.nvidia.com/v2/nvcf/pexec/functions/8a3c3905-1894-4340-9b48-360e58888009"
    
    # Your NVIDIA API key is passed in the headers
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }
    
    # The amino acid sequence is the main payload
    payload = {
        "sequence": sequence,
        "output_format": "pdb" # Ensure the output is a PDB file
    }

    try:
        # Make the POST request to the API
        response = requests.post(invoke_url, headers=headers, json=payload)
        response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)

        # The PDB content is in the response body
        pdb_content = response.text

        # Save the PDB content to a file
        with open(output_pdb_file, 'w') as f:
            f.write(pdb_content)
        print(f"Successfully saved predicted structure to '{output_pdb_file}'")
        return True

    except requests.exceptions.RequestException as e:
        print(f"An error occurred while calling the API: {e}")
        # Try to print more details from the response if available
        try:
            print(f"Response content: {response.text}")
        except:
            pass
        return False

# --- Part 2: 3D Visualization of the Protein Structure ---

def visualize_protein(pdb_file, output_html_file, style='fast'):
    """
    Creates an interactive 3D visualization of a protein from a PDB file.

    Args:
        pdb_file (str): Path to the PDB file.
        output_html_file (str): Path to save the interactive HTML file.
        style (str): 'fast' for a quick cartoon view, 'detailed' for cartoon + sticks.
    """
    if not os.path.exists(pdb_file):
        print(f"Error: PDB file '{pdb_file}' not found. Cannot visualize.")
        return

    print(f"Generating '{style}' visualization from '{pdb_file}'...")
    
    # Read the PDB file content
    with open(pdb_file, 'r') as f:
        pdb_data = f.read()

    # Create a py3Dmol viewer object
    view = py3Dmol.view(width=800, height=600)

    # Add the protein model from the PDB data
    view.addModel(pdb_data, 'pdb')

    # Set the style based on the chosen option
    if style == 'detailed':
        # 'cartoon' for the secondary structures (helices, sheets)
        # 'stick' for the side chains and other residues. Can be slow.
        view.setStyle({'cartoon': {'color': 'spectrum'}, 'stick': {}})
    else: # 'fast' style is the default
        # Only render the cartoon view, which is much faster.
        view.setStyle({'cartoon': {'color': 'spectrum'}})


    # Center the view on the protein
    view.zoomTo()

    # Save the interactive visualization to an HTML file
    view.write_html(output_html_file)
    print(f"Successfully saved visualization to '{output_html_file}'")
    
    # If running in a Jupyter Notebook, this will display the viewer directly
    # view.show()


# --- Main execution ---
if __name__ == "__main__":
    # Load the API key from environment variables.
    # Make sure you have a .env file in the same directory with:
    # NVIDIA_API="nvapi-YourActualApiKeyGoesHere"
    my_api_key = os.environ.get("NVIDIA_API_KEY")

    # Check if the API key was loaded successfully
    if not my_api_key:
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
        print("!!! ERROR: NVIDIA_API key not found.                        !!!")
        print("!!! Please create a '.env' file in the same directory as    !!!")
        print("!!! this script and add your key like this:                 !!!")
        print("!!! NVIDIA_API=\"nvapi-YourActualApiKeyGoesHere\"             !!!")
        print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    else:
        # Example amino acid sequence (Trp-Cage protein, a small, fast-folding miniprotein)
        # You can replace this with any protein sequence you want to model.
        amino_acid_sequence = "NLYIQWLKDGGPSSGRPPPS"

        # --- CHOOSE YOUR VISUALIZATION STYLE ---
        # 'fast':     Quickly renders the protein's backbone (cartoon view). Recommended.
        # 'detailed': Renders backbone and all atoms (cartoon + stick view). Can be slow.
        visualization_style = 'fast' 

        # Define the output filenames
        pdb_filename = "predicted_protein.pdb"
        html_filename = "protein_visualization.html"

        # Step 1: Predict the structure
        if predict_protein_structure(my_api_key, amino_acid_sequence, pdb_filename):
            # Step 2: Visualize the predicted structure using the chosen style
            visualize_protein(pdb_filename, html_filename, style=visualization_style)

