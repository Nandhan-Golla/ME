# Q-VEDHA: Quantum-Enhanced Drug Discovery & Hypothesis Analysis

A cutting-edge research platform that combines quantum computing, AI, and molecular simulation for accelerated therapeutic discovery. Upload clinical data, analyze with Gemini 2.5 Pro, and discover novel drug candidates using quantum algorithms.

## 🚀 Features

### Core Capabilities
- **Clinical Data Analysis**: Upload and process medical reports (PDF, CSV, images)
- **LLM Integration**: Gemini 2.5 Pro for intelligent data interpretation
- **Quantum Computing**: VQE, QAOA, and Grover algorithms for molecular optimization
- **AlphaFold Integration**: Protein structure retrieval and binding site prediction
- **Virtual Patient Twin**: Personalized simulation with survival constant λ prediction
- **Researcher Chat**: Interactive AI assistant for pipeline exploration

### Quantum Algorithms
- **QAOA-FS**: Quantum Approximate Optimization for feature selection
- **VQE**: Variational Quantum Eigensolver for molecular energy calculation
- **Quantum Kernels**: Entangled embeddings for similarity analysis
- **Grover Search**: Quantum search for high-scoring molecules

### Technology Stack
- **Frontend**: Next.js 14, React, TypeScript, Tailwind CSS, Framer Motion
- **Backend**: Node.js, Express, SQLite
- **Quantum**: Qiskit, Python quantum service
- **AI**: Google Gemini 2.5 Pro API
- **Molecular**: RDKit for cheminformatics
- **Visualization**: Recharts, custom molecular renderers

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.8+ with pip
- Google Gemini API key
- IonQ API key (optional, for quantum cloud execution)

## 🛠️ Installation

### 1. Clone Repository
```bash
git clone <repository-url>
cd Q-VEDHA
```

### 2. Environment Setup
Create `.env` file in the root directory:
```bash
# Required
GEM="your_gemini_api_key_here"

# Optional (for IonQ quantum cloud)
IONQ="your_ionq_api_key_here"
```

### 3. Backend Setup
```bash
cd backend
npm install

# Install Python dependencies
pip install -r python/requirements.txt

# Start backend server
npm run dev
```

### 4. Frontend Setup
```bash
cd main-src-UI
npm install

# Start frontend development server
npm run dev
```

### 5. Access Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:3001
- Health Check: http://localhost:3001/api/health

## 🔬 Usage

### Basic Workflow

1. **Login**: Access the platform through the login interface
2. **Upload Data**: Drag and drop clinical reports (PDF, CSV, images)
3. **Run Pipeline**: Click "Run Pipeline" to start the analysis
4. **Monitor Progress**: Watch real-time pipeline execution
5. **Review Results**: Explore generated molecules and virtual twin simulations
6. **Research Chat**: Ask questions about any stage of the analysis

### Pipeline Stages

1. **File Upload & Processing**: Extract data from clinical reports
2. **LLM Synopsis**: Gemini analyzes data and suggests conditions
3. **AlphaFold Targets**: Fetch relevant protein structures
4. **Quantum Feature Selection**: QAOA identifies important biomarkers
5. **Molecule Generation**: AI proposes candidate compounds
6. **VQE Scoring**: Quantum energy optimization and scoring
7. **Virtual Twin Simulation**: Personalized patient modeling
8. **Results**: Surface viable candidates with λ ≥ 0.8

### API Endpoints

```bash
# Core Pipeline
POST /api/upload          # Upload clinical files
POST /api/synopsis        # Generate LLM analysis
POST /api/targets         # Fetch AlphaFold structures
POST /api/molecules/generate  # Generate candidate molecules

# Quantum Services
POST /api/quantum/feature-select  # QAOA feature selection
POST /api/quantum/score          # VQE molecular scoring
POST /api/twin/simulate          # Virtual patient simulation

# Utilities
GET  /api/runs/:id        # Get run status and results
POST /api/chat           # Researcher chat interface
GET  /api/health         # Service health check
```

## 🧬 Quantum Implementation

### VQE (Variational Quantum Eigensolver)
- Estimates molecular binding energies
- Uses hardware-efficient ansätze
- SPSA/COBYLA optimizers
- Supports both Aer simulator and IonQ hardware

### QAOA (Quantum Approximate Optimization Algorithm)
- Feature selection via mutual information maximization
- Ising Hamiltonian formulation
- Configurable circuit depth and shots

### Quantum Kernels
- Entangled embeddings for clinical data blocks
- SWAP test for similarity computation
- Angle encoding with entangling layers

## 🔬 Research Applications

### Supported Use Cases
- **Infectious Disease**: Antimicrobial drug discovery
- **Oncology**: Targeted therapy development
- **Metabolic Disorders**: Enzyme inhibitor design
- **Cardiovascular**: Cardioprotective compounds
- **Neurological**: CNS-active molecules

### Safety & Compliance
- Research use only - not for clinical diagnosis
- No medical advice provided
- Complete audit trails maintained
- Uncertainty quantification included
- PII redaction and local-only modes available

## 📊 Example Results

### Successful Pipeline Output
```json
{
  "viable_candidates": [
    {
      "smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
      "lambda": 0.847,
      "vqe_energy": -1.234,
      "score": 0.892,
      "rationale": "Optimized binding affinity with low toxicity profile"
    }
  ],
  "quantum_metrics": {
    "vqe_iterations": 127,
    "qaoa_energy": -2.456,
    "feature_selection_score": 0.789
  }
}
```

## 🐛 Troubleshooting

### Common Issues

**Backend Connection Error**
```bash
# Check if backend is running
curl http://localhost:3001/api/health

# Restart backend
cd backend && npm run dev
```

**Quantum Service Errors**
```bash
# Install Python dependencies
pip install -r backend/python/requirements.txt

# Test quantum service
cd backend/python
python quantum_service.py feature_selection < test_data.json
```

**File Upload Issues**
- Ensure files are under 50MB
- Supported formats: PDF, DOC, DOCX, TXT, CSV, JSON, JPG, PNG
- Check backend logs for processing errors

### Performance Optimization
- Use IonQ backend for larger quantum circuits
- Adjust VQE iteration limits for faster execution
- Enable file caching for repeated analyses

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Guidelines
- Follow TypeScript best practices
- Add tests for new quantum algorithms
- Update documentation for API changes
- Ensure research safety compliance

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

**FOR RESEARCH USE ONLY**

This platform is designed for computational research and drug discovery exploration. It is not intended for clinical diagnosis, treatment decisions, or medical advice. All outputs should be validated through appropriate experimental and clinical processes before any therapeutic application.

## 🙏 Acknowledgments

- **Qiskit**: Quantum computing framework
- **Google AI**: Gemini 2.5 Pro language model
- **AlphaFold**: Protein structure database
- **RDKit**: Cheminformatics toolkit
- **IonQ**: Quantum cloud computing platform

## 📞 Support

For technical support or research collaboration inquiries:
- Create an issue in this repository
- Contact the development team
- Join our research community discussions

---

**Built with ⚛️ Quantum Computing and 🧠 Artificial Intelligence**