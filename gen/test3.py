import requests
import os
import dotenv

dotenv.load_dotenv()

def esmfold_with_nvidia(sequence: str, api_key: str, output_file: str = "protein_output.pdb"):
    """
    Use NVIDIA BioNeMo Health API ESMFold to generate a PDB file from a protein sequence.
    """
    url = "https://health.api.nvidia.com/v1/biology/nvidia/esmfold"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "accept": "application/json",
        "Content-Type": "application/json"
    }

    payload = {
        "sequence": sequence
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 200:
        result = response.json()
        print("[DEBUG] Keys in response:", result.keys())

        pdb_list = result.get("pdbs", [])
        if isinstance(pdb_list, list) and len(pdb_list) > 0:
            pdb_str = pdb_list[0]  # take the first predicted structure

            os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
            with open(output_file, "w") as f:
                f.write(pdb_str)
            print(f"[✅] PDB structure saved to: {output_file}")
        else:
            print("[⚠️] No PDB found in `pdbs` list:", result)
    else:
        print(f"[❌] Error {response.status_code}: {response.text}")


if __name__ == "__main__":
    # Replace with your NVIDIA API key and sequence
    API_KEY = os.environ.get("NAPI_KEY")
    if not API_KEY:
        raise ValueError("Please set the 'NAPI_KEY' environment variable with your NVIDIA API key.")
    SEQUENCE = "MDILCEENTSLSSTTNSLMQLNDDTRLYSNDFNSGEANTSDAFNWTVDSENRTNLSCEGCLSPSCLSLLHLQEKNWSALLTAVVIILTIAGNILVIMAVSLEKKLQNATNYFLMSLAIADMLLGFLVMPVSMLTILYGYRWPLPSKLCAVWIYLDVLFSTASIMHLCAISLDRYVAIQNPIHHSRFNSRTKAFLKIIAVWTISVGISMPIPVFGLQDDSKVFKEGSCLLADDNFVLIGSFVSFFIPLTIMVITYFLTIKSLQKEATLCVSDLGTRAKLASFSFLPQSSLSSEKLFQRSIHREPGSYTGRRTMQSISNEQKACKVLGIVFFLFVVMWCPFFITNIMAVICKESCNEDVIGALLNVFVWIGYLSSAVNPLVYTLFNKTYRSAFSRYIQCQYKENKKPLQLILVNTIPALAYKSSQLQMGQKKNSKQDAKTTDNDCSMVALGKQHSEEASKDNSDGVNEKVSCV"

    esmfold_with_nvidia(SEQUENCE, API_KEY, "protein_output.pdb")
