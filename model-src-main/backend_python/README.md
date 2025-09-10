# Q-VEDHA Backend (Python)

This is the Python version of the Q-VEDHA backend, converted from the original Node.js implementation. It provides the same functionality with improved quantum computing integration and better performance for scientific computing tasks.

## Features

- **FastAPI** - Modern, fast web framework for building APIs
- **Quantum Computing** - Integrated Qiskit for quantum algorithms (QAOA, VQE, Grover)
- **AI Integration** - Direct Gemini file upload for enhanced accuracy and multi-format support
- **AlphaFold Integration** - Protein structure fetching and analysis
- **Advanced File Processing** - Direct upload to Gemini (PDF, DOCX, images, audio) with text fallback
- **SQLite Database** - Lightweight database for storing runs and results
- **Virtual Twin Simulation** - Personalized drug response modeling

### 🚀 New: Direct File Upload to Gemini

The Python backend now supports direct file upload to Google's Gemini AI, eliminating the need for manual text extraction:

**Supported Formats:**
- **Documents**: PDF, DOCX, DOC, RTF, TXT, MD, CSV, JSON
- **Images**: JPG, JPEG, PNG, GIF, BMP, WEBP  
- **Audio**: MP3, WAV, AIFF, AAC, OGG, FLAC

**Benefits:**
- ✅ **Better Accuracy** - Preserves document structure and formatting
- ✅ **No Text Extraction** - Direct processing by Gemini
- ✅ **Complex Layouts** - Handles tables, charts, and images
- ✅ **Smart Fallback** - Automatic text extraction if direct upload fails

**Demo:**
```bash
python example_direct_upload.py
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Navigate to the Python backend directory:**
   ```bash
   cd model-src-main/backend_python
   ```

2. **Run the setup script:**
   ```bash
   python start.py
   ```
   
   This will:
   - Check Python version
   - Install dependencies
   - Create necessary directories
   - Check environment configuration
   - Start the server

### Manual Installation

If you prefer manual setup:

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create directories:**
   ```bash
   mkdir -p data cache/alphafold uploads
   ```

3. **Set environment variables:**
   Create a `.env` file in the parent directory with:
   ```
   GEM=your_gemini_api_key
   IONQ=your_ionq_api_key
   PORT=5000
   ```

4. **Start the server:**
   ```bash
   python main.py
   ```
   
   Or with uvicorn:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 5000 --reload
   ```

## API Endpoints

### Core Endpoints

- `GET /api/health` - Health check
- `POST /api/upload` - Upload files and create run
- `GET /api/runs/{id}` - Get run details
- `GET /api/runs` - Get all runs

### Processing Pipeline

1. `POST /api/extract-patient-data` - Extract patient data from files
2. `POST /api/synopsis` - Generate LLM synopsis
3. `POST /api/targets` - Determine protein targets
4. `POST /api/quantum/feature-select` - Quantum feature selection
5. `POST /api/molecules/generate` - Generate candidate molecules
6. `POST /api/quantum/score` - VQE scoring
7. `POST /api/twin/simulate` - Virtual twin simulation

### Interactive

- `POST /api/chat` - Chat with research assistant

## Architecture

### Services

- **GeminiService** - AI-powered analysis and molecule generation
- **QuantumService** - Quantum computing algorithms (QAOA, VQE, Grover)
- **AlphaFoldService** - Protein structure fetching and analysis
- **DatabaseService** - SQLite database operations
- **FileProcessor** - File upload and content extraction

### Database Schema

- **runs** - Main pipeline executions
- **molecules** - Individual molecule records
- **vqe_traces** - Quantum optimization traces
- **chat_history** - Researcher interactions
- **quantum_jobs** - Quantum computation tracking

## Quantum Computing Features

### QAOA Feature Selection
- Quantum Approximate Optimization Algorithm
- Feature selection for molecular properties
- Configurable depth and optimization parameters

### VQE Molecular Scoring
- Variational Quantum Eigensolver
- Energy calculation for molecular binding
- Optimization trace recording

### Virtual Twin Simulation
- Personalized pharmacokinetic modeling
- Survival probability (λ) calculation
- Safety and efficacy predictions

### Grover Search
- Quantum search for optimal molecules
- Threshold-based candidate filtering
- Quadratic speedup over classical search

## Configuration

### Environment Variables

- `GEM` - Google Gemini API key
- `IONQ` - IonQ quantum computing API key
- `PORT` - Server port (default: 5000)
- `NODE_ENV` - Environment mode

### Quantum Backends

- **Aer Simulator** - Local quantum simulation (default)
- **IonQ** - Cloud quantum computing (requires API key)

## Development

### Project Structure

```
backend_python/
├── main.py              # FastAPI application
├── start.py             # Setup and startup script
├── requirements.txt     # Python dependencies
├── models/
│   └── schemas.py       # Pydantic models
├── services/
│   ├── gemini_service.py
│   ├── quantum_service.py
│   ├── alphafold_service.py
│   ├── database_service.py
│   └── file_processor.py
├── data/                # SQLite database
├── cache/               # API response cache
└── uploads/             # Uploaded files
```

### Adding New Features

1. **New API Endpoint:**
   - Add route to `main.py`
   - Create Pydantic model in `models/schemas.py`
   - Implement business logic in appropriate service

2. **New Quantum Algorithm:**
   - Add method to `QuantumService`
   - Create quantum circuit implementation
   - Add database tracking if needed

3. **New File Type:**
   - Add processor to `FileProcessor`
   - Update supported types mapping
   - Add extraction logic

## Performance

### Optimizations

- **Async/Await** - Non-blocking I/O operations
- **Connection Pooling** - Efficient database connections
- **Caching** - AlphaFold API response caching
- **Batch Processing** - Multiple file processing

### Monitoring

- Health check endpoint for service monitoring
- Detailed error logging and tracking
- Quantum job execution tracking

## Security

- Input validation with Pydantic models
- File type restrictions
- SQL injection prevention with parameterized queries
- CORS configuration for cross-origin requests

## Troubleshooting

### Common Issues

1. **Import Errors:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Permission Errors:**
   ```bash
   chmod +x start.py
   ```

3. **Port Already in Use:**
   ```bash
   export PORT=5001
   python main.py
   ```

4. **Quantum Backend Issues:**
   - Check IonQ API key configuration
   - Verify Qiskit installation
   - Use Aer simulator for local testing

### Logs

- Server logs printed to console
- Error details in API responses
- Database operation logging

## Migration from Node.js

### Key Differences

- **Framework:** Express.js → FastAPI
- **Database:** sqlite3 → aiosqlite
- **Quantum:** Custom simulation → Qiskit
- **AI:** Direct API calls → google-generativeai
- **File Processing:** Various libraries → Unified approach

### Compatibility

- Same API endpoints and request/response formats
- Compatible database schema
- Identical business logic and algorithms

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Submit a pull request

## License

This project is part of the Q-VEDHA quantum drug design platform.