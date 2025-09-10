from flask import Flask, jsonify
from flask_cors import CORS
import subprocess
import sys
import os

# Initialize the Flask application
app = Flask(__name__)
# Enable Cross-Origin Resource Sharing (CORS) to allow your React app to make requests
CORS(app)

@app.route('/')
def index():
    """Provides a simple status page to confirm the server is running."""
    return "<h1>✅ Python Pipeline Server is running.</h1><p>Ready to receive requests at /api/start-pipeline.</p>"


@app.route('/api/start-pipeline', methods=['POST'])
def start_pipeline():
    """
    This endpoint receives a request from the frontend and executes the main2.py script.
    """
    try:
        script_path = 'main2.py'
        print(f"✅ Received request. Checking for {script_path}...")

        if not os.path.exists(script_path):
             print(f"❌ Error: {script_path} not found in the current directory.")
             return jsonify({
                "message": f"Server error: {script_path} not found."
             }), 500

        print(f"🚀 Executing {script_path}...")
        
        # Use subprocess.Popen to run the script.
        # sys.executable ensures we use the same Python interpreter that is running the server.
        process = subprocess.Popen(
            [sys.executable, script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1, # Line-buffered output
            universal_newlines=True
        )

        # Stream the script's output to the server's console in real-time
        log_output = []
        for line in process.stdout:
            print(f"[main2.py] {line.strip()}")
            log_output.append(line)

        # Wait for the script to finish and capture any errors
        process.wait()
        stderr_output = process.stderr.read()

        if process.returncode != 0:
            print(f"❌ Error executing script: {stderr_output}")
            return jsonify({
                "message": "Pipeline script failed during execution.", 
                "log": stderr_output
            }), 500

        print("✅ Script executed successfully.")
        return jsonify({
            "message": "Pipeline job submitted to IonQ successfully!",
            "log": "".join(log_output)
        }), 200

    except Exception as e:
        print(f"❌ Server error: {e}")
        return jsonify({
            "message": "An unexpected error occurred on the Python server.", 
            "error": str(e)
        }), 500

if __name__ == '__main__':
    # Run the server on port 5001 to avoid conflicts with your React app
    print("Starting Python server at http://localhost:5002")
    app.run(debug=True, port=5002)

