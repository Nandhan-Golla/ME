import os
import numpy as np
from sklearn.model_selection import train_test_split
from qiskit_algorithms.optimizers import COBYLA
from qiskit.circuit.library import ZZFeatureMap, RealAmplitudes
from qiskit_machine_learning.algorithms.classifiers import VQC
from qiskit_ionq import IonQProvider
from qiskit.primitives import Sampler
import dotenv
from qiskit import transpile

dotenv.load_dotenv()
api = os.environ.get("STD_IONQ")


try:
    provider = IonQProvider(api)
    # Change the backend to the noisy simulator
    simulator_backend = provider.get_backend("simulator")
    simulator_backend.set_options(noise_model="aria-1")
    print("Successfully connected to the IonQ Aria 1 Noisy Quantum Simulator.")
except Exception as e:
    print(f"Error initializing IonQ provider: {e}")
    print("Please ensure your IONQ_API_KEY environment variable is set correctly.")
    exit()

# 2. Prepare the Training Data
num_qubits = 15
num_samples = 50
np.random.seed(0)

# Generate random data for a complex classification problem
X = np.random.rand(num_samples, num_qubits)
Y = np.random.randint(0, 2, size=num_samples)

# Split the data into training and testing sets
X_train, X_test, Y_train, Y_test = train_test_split(X, Y, test_size=0.2, random_state=42)

print("--- Data Sample ---")
print("Training data shape:", X_train.shape)
print("Testing data shape:", X_test.shape)
print("Sample training data:", X_train[:5])
print("Sample training labels:", Y_train[:5])


# 3. Build the Quantum Machine Learning Components
feature_map = ZZFeatureMap(feature_dimension=num_qubits, reps=1)
print("\n--- Feature Map Circuit ---")
print(feature_map.decompose())

ansatz = RealAmplitudes(num_qubits=num_qubits, reps=3)
print("\n--- Ansatz Circuit ---")
print(ansatz.decompose())

optimizer = COBYLA(maxiter=100)



print("\n--- Submitting Feature Map Circuits to the IonQ Platform ---")
# Submit each training data point's feature map circuit as a separate job.
# We create a new circuit, then bind the parameters and submit the job.
for i, data_point in enumerate(X_train):
    bound_feature_map = feature_map.assign_parameters(data_point)
    trns = transpile(bound_feature_map, simulator_backend)
    job = simulator_backend.run(trns, shots=100)
    print(f"Submitted job for data point {i+1} with ID: {job.job_id()}")

print("\n--- All training and prediction jobs have been submitted to the IonQ platform. ---")
print("Please check your IonQ dashboard to view the job IDs, status, and results.")

# 4. Create and Train the VQC
# The correct way to get a Sampler instance for the IonQ backend
# is to use the provider's `get_sampler` method, which handles the
# compatibility between Qiskit primitives and the IonQ backend.
ionq_sampler = Sampler()

vqc = VQC(
    sampler=ionq_sampler,
    feature_map=feature_map,
    ansatz=ansatz,
    optimizer=optimizer,
)

print(f"\n--- Starting VQC Training on IonQ Simulator with {num_qubits} qubits ---")
# The vqc.fit() method is a hybrid quantum-classical algorithm.
# It automatically submits multiple jobs to the IonQ backend for each
# optimization step. You will see these appear on your dashboard.
vqc.fit(X_train, Y_train)
print("Training complete.")

# 5. Evaluate the Model's Performance
# The score() method also uses the sampler primitive, so these jobs
# will also be sent to the IonQ platform.
score_train = vqc.score(X_train, Y_train)
score_test = vqc.score(X_test, Y_test)

print(f"\nTraining Accuracy: {score_train:.2f}")
print(f"Testing Accuracy: {score_test:.2f}")

