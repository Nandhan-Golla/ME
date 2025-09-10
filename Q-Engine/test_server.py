import google.generativeai as genai
import json
import os
import dotenv

dotenv.load_dotenv()

# --- Configuration ---
# IMPORTANT: Store your API key securely. Do not hardcode it in production.
# Use environment variables or a secret manager.
try:
    # Replace "YOUR_API_KEY" with your actual Gemini API key
    api = os.environ.get("GEM1") 
    genai.configure(api_key=api)

except AttributeError:
    print("Please set the 'GEMINI_API_KEY' environment variable.")
    exit()


def extract_medical_data_to_json(file_path: str):
    """
    Uploads a medical report, processes it with Gemini, and returns all
    extracted parameters as a JSON object.

    Args:
        file_path (str): The local path to the medical report file (e.g., PDF, JPG).

    Returns:
        dict: A dictionary containing the extracted medical data.
              Returns an error dictionary if the process fails.
    """
    print(f"Processing file: {file_path}...")
    
    # 1. Set up the generative model
    # Using a model that supports vision capabilities
    model = genai.GenerativeModel(model_name="gemini-2.5-pro")

    try:
        # 2. Upload the file to the Gemini API
        # The API handles various file types like PDF, JPG, PNG, etc.
        print("Uploading file...")
        uploaded_file = genai.upload_file(path=file_path)
        print(f"File uploaded successfully. File URI: {uploaded_file.uri}")

        # 3. Create the prompt for the model
        # This prompt instructs the model to act as a medical data extractor
        # and to return a comprehensive JSON object.
        prompt = """
        You are a highly specialized medical data extraction AI.
        Your task is to analyze the provided medical report and extract **all** available information into a structured JSON format.

        Please extract the following details and any other relevant data points you find:

        1.  **Patient Information**: Name, Age, Gender, Patient ID, Contact Information.
        2.  **Report Details**: Report Date, Report Type (e.g., Blood Test, MRI Scan), Referring Doctor.
        3.  **Test Results**: For each test, extract the Parameter Name, Value, Unit, and Reference Range. Structure this as a list of objects.
        4.  **Doctor's Notes/Impressions**: Any summary, diagnosis, or comments from the physician.
        5.  **Lab Information**: Name and address of the laboratory.

        If a value is not present, use `null`. Ensure the output is a single, valid JSON object only. Do not include any explanatory text before or after the JSON block.
        """

        # 4. Generate content using the prompt and the uploaded file
        print("Generating content from the model...")
        response = model.generate_content([prompt, uploaded_file])

        # 5. Clean and parse the response to get the JSON
        # The model's response might include backticks (```json ... ```)
        # which need to be removed before parsing.
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        
        # Convert the cleaned string to a Python dictionary
        json_output = json.loads(cleaned_response)
        
        return json_output

    except FileNotFoundError:
        return {"error": f"File not found at path: {file_path}"}
    except Exception as e:
        # Catching other potential errors (API errors, parsing errors, etc.)
        return {"error": f"An error occurred: {str(e)}"}


# --- Example Usage ---
if __name__ == "__main__":
    # Replace 'path/to/your/medical_report.pdf' with the actual file path.
    # This can be a PDF, JPG, PNG, or other supported file types.
    report_path = input("Enter the path to your medical report file: ").strip() 
    
    # Check if the placeholder path has been changed
    if report_path == 'path/to/your/medical_report.pdf':
        print("\n⚠️  Please update the 'report_path' variable with the actual path to your medical report file.")
    else:
        extracted_data = extract_medical_data_to_json(report_path)

        # Pretty-print the final JSON output
        print("\n--- Extracted Medical Data (JSON) ---")
        print(json.dumps(extracted_data, indent=2))