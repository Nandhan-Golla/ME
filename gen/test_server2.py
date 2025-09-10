import py3Dmol
import webbrowser
import os

def save_and_open_pdb_html(pdb_file: str, output_html: str = "protein_viewer.html"):
    """
    Generate a standalone HTML file to visualize a PDB in 3D using py3Dmol,
    and open it in the default web browser.
    """
    # Read PDB contents
    with open(pdb_file, "r") as f:
        pdb_data = f.read()

    # Create py3Dmol view
    view = py3Dmol.view(width=800, height=600)
    view.addModel(pdb_data, "pdb")
    view.setStyle({"cartoon": {"color": "spectrum"}})
    view.zoomTo()

    # Generate HTML
    html = view._make_html()

    # Save to file
    with open(output_html, "w") as f:
        f.write(html)

    # Open in browser
    abs_path = os.path.abspath(output_html)
    webbrowser.open(f"file://{abs_path}")

    print(f"[✅] Saved viewer to {output_html} and opened in browser.")

# Example usage
if __name__ == "__main__":
    save_and_open_pdb_html("protein_output.pdb", "protein_viewer.html")
