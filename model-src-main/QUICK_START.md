# Q-VEDHA Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Set Up Environment
```bash
# Create .env file with your API keys
echo 'GEM="your_gemini_api_key_here"' > .env
echo 'IONQ="your_ionq_api_key_here"' >> .env  # Optional
```

### 2. Start the Platform
```bash
# Linux/Mac
./start.sh

# Windows
start.bat
```

### 3. Access the Platform
- **Frontend**: http://localhost:3000
- **Backend**: http://localhost:5000
- **Health Check**: http://localhost:5000/api/health

## 🧪 Test the System
```bash
python3 test_system.py
```

## 🔬 Using Q-VEDHA

### Basic Workflow
1. **Login** → Access the platform
2. **Upload Files** → Drag & drop clinical reports (PDF, CSV, images)
3. **Run Pipeline** → Click "Run Pipeline" to start analysis
4. **Monitor Progress** → Watch real-time quantum computation
5. **Review Results** → Explore molecules with λ ≥ 0.8

### Pipeline Stages
- **File Processing** → Extract clinical data
- **LLM Analysis** → Gemini 2.5 Pro generates hypotheses
- **AlphaFold Targets** → Fetch protein structures
- **QAOA Feature Selection** → Quantum feature optimization
- **Molecule Generation** → AI proposes candidates
- **VQE Scoring** → Quantum energy calculation
- **Virtual Twin** → Patient simulation with survival λ
- **Results** → Surface viable drug candidates

## 🎯 Key Features

### Quantum Algorithms
- **VQE**: Molecular energy optimization
- **QAOA**: Feature selection via mutual information
- **Quantum Kernels**: Clinical data similarity
- **Grover Search**: High-scoring molecule discovery

### AI Integration
- **Gemini 2.5 Pro**: Clinical analysis and molecule design
- **AlphaFold**: Protein structure prediction
- **Virtual Twin**: Personalized patient modeling

### Research Tools
- **Interactive Chat**: Ask questions about any analysis stage
- **Energy Traces**: Visualize quantum optimization
- **Molecular Gallery**: Sort and filter candidates
- **Safety Analysis**: Toxicity and efficacy prediction

## 📊 Success Criteria
- **λ ≥ 0.8**: Viable drug candidates
- **VQE Convergence**: Optimized molecular energies
- **Feature Selection**: Relevant biomarkers identified
- **Safety Profile**: Low toxicity predictions

## ⚠️ Important Notes
- **Research Use Only** - Not for clinical diagnosis
- **API Keys Required** - Gemini API key is mandatory
- **Quantum Simulation** - Uses mock quantum service by default
- **Data Privacy** - All processing is local

## 🛠️ Troubleshooting

### Common Issues
```bash
# Backend not starting
cd backend && npm install && npm start

# Frontend build errors
cd main-src-UI && npm install && npm run build

# Python dependencies
python3 -m pip install numpy requests

# Test quantum service
cd backend/python && python3 quantum_service_simple.py feature_selection < test_data.json
```

### Performance Tips
- Use smaller file sizes for faster processing
- Enable IonQ for real quantum computation
- Adjust VQE iterations for speed vs accuracy

## 📞 Support
- Check logs in terminal for error details
- Verify API keys in .env file
- Ensure ports 3000 and 5000 are available
- Run `python3 test_system.py` to verify setup

---

**Ready to discover quantum-enhanced therapeutics? Start uploading your clinical data!** 🧬⚛️