# This script demonstrates how to create a feature map quantum circuit using Qiskit and
# submit it for execution to an an IonQ quantum computer.

import os
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import ZZFeatureMap
from qiskit_ionq import IonQProvider
import dotenv

dotenv.load_dotenv()

# --- IMPORTANT: Set up your IonQ API token ---
# There are two ways to do this. The first is to set an environment variable
# named IONQ_API_TOKEN. This is the most secure method.
# Alternatively, you can directly paste your token below, but be cautious with
# sharing this file.
# You can get your API key from the IonQ dashboard: https://cloud.ionq.com/settings/keys

# Method 1: Load from environment variable (recommended)
# token = os.getenv("IONQ_API_TOKEN")

# Method 2: Paste your token directly here
token = os.environ.get("STD_IONQ") # <--- REPLACE WITH YOUR ACTUAL IONQ API KEY

# Verify that the token is set
if not token:
    raise ValueError("IonQ API token is not set. Please set the IONQ_API_KEY environment variable or paste your token into the script.")

# --- Step 1: Initialize the IonQ Provider and Backend ---
# The provider is the main entry point for connecting to IonQ's services.
# We will get two backends: the simulator for quick testing and the QPU for real hardware.
print("Initializing IonQ provider...")
provider = IonQProvider(token)

# Get the available backends
backends = provider.backends()
print("Available backends:", [backend.name() for backend in backends])

# Choose a backend for execution. 'ionq_simulator' is great for testing.
# For real execution, you would select 'ionq_qpu' or 'ionq_qpu.aria-1' etc.
backend_name = "simulator"
try:
    backend = provider.get_backend(backend_name)
    backend.set_options(noise_model="aria-1")  # Use the noisy simulator
    print(f"Using backend: {backend.name()}")
except ValueError:
    print(f"Backend '{backend_name}' not found. Please check your IonQ access.")
    exit()

# Set a custom job name based on your request
job_name = "QV-Drug-1" # The iteration number can be a variable in a loop if you are running multiple jobs

# --- Step 2: Define the Feature Map Circuit ---
# A feature map is a quantum circuit that encodes classical data into a quantum state.
# We will use the ZZFeatureMap from Qiskit's circuit library.
# We define a simple dataset with 20 features for demonstration.

num_features = 20
data = [0.1, 0.5, 0.9, 0.2, 0.8, 0.4, 0.6, 0.3, 0.7, 0.55, 0.25, 0.75, 0.15, 0.85, 0.35, 0.65, 0.45, 0.95, 0.05, 0.9]

# The number of qubits in the circuit must equal the number of features.
feature_map = ZZFeatureMap(feature_dimension=num_features, reps=2, entanglement="linear")

# A feature map is a parameterized circuit. To run it, we need to bind the data.
# First, we bind the classical data to the circuit's parameters.
bound_circuit = feature_map.assign_parameters(data)

# Add a measurement layer to the circuit to read out the results.
bound_circuit.measure_all()

# --- Step 3: Transpile the Circuit ---
# Transpilation is the process of converting a high-level circuit into a
# simpler one that can be run on a specific quantum device.
print("\nTranspiling the circuit for the IonQ backend...")
transpiled_circuit = transpile(bound_circuit, backend)

# Draw the transpiled circuit to visualize it.
print("--- Transpiled Circuit ---")
# print(transpiled_circuit.draw(output='text')) # This can be very long, commented out for cleaner server logs


# --- Step 4: Submit the Job to the IonQ Backend with a Custom Name ---
# Now, we submit the transpiled circuit to the chosen backend.
# We pass the custom job name in the `job_name` argument.
# The 'shots' parameter determines how many times the circuit is executed.
# More shots lead to more stable statistical results.

print(f"\nSubmitting job '{job_name}' to the {backend.name()} backend...")
# --- EDITED: Replaced user input with a default value for automated execution ---
shots = 1024 
print(f"Using {shots} shots.")
# -----------------------------------------------------------------------------
job = backend.run(transpiled_circuit, shots=shots, job_name=job_name)

# Print the job ID so you can track it on the IonQ dashboard.
print(f"Job submitted! Job ID: {job.job_id()}")

# --- Step 5: Wait for the Job to Complete and Retrieve Results ---
# The job is asynchronous. We will wait for it to finish.
# This part of the script will block until the job is done.
# You can monitor the progress on your IonQ dashboard using the job ID.

print("\nWaiting for the job to complete...")
result = job.result()
print("Job finished!")

# Get the measurement counts from the results.
counts = result.get_counts()
print("\n--- Measurement Counts ---")
print(counts)

# You can also view the circuit on the IonQ dashboard by searching for your Job ID.
print("\nResults successfully retrieved. Check the IonQ dashboard for more details on your job.")
