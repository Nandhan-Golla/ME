#!/bin/bash

# Q-VEDHA Startup Script
echo "🚀 Starting Q-VEDHA Platform..."

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "Please create .env file with your API keys:"
    echo "GEM=\"your_gemini_api_key\""
    echo "IONQ=\"your_ionq_api_key\" # Optional"
    exit 1
fi

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found! Please install Node.js 18+"
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found! Please install Python 3.8+"
    exit 1
fi

echo "✅ Prerequisites check passed"

# Function to choose backend
choose_backend() {
    echo ""
    echo "🔧 Choose backend implementation:"
    echo "1) Node.js (Original - Fast startup)"
    echo "2) Python (Enhanced - Quantum computing with Qiskit)"
    echo ""
    read -p "Enter your choice (1 or 2, default: 1): " backend_choice
    
    case $backend_choice in
        2)
            echo "🐍 Using Python backend with enhanced quantum features..."
            BACKEND_TYPE="python"
            ;;
        *)
            echo "📦 Using Node.js backend..."
            BACKEND_TYPE="nodejs"
            ;;
    esac
}

# Function to start Node.js backend
start_nodejs_backend() {
    echo "📦 Installing Node.js backend dependencies..."
    cd backend
    if [ ! -d "node_modules" ]; then
        npm install
    fi

    # Install Python dependencies for quantum service
    echo "🐍 Installing Python quantum dependencies..."
    if [ -f "/home/nandhan/work/oth/Research/Quantum-Synthesizer/.venv/bin/activate" ]; then
        source /home/nandhan/work/oth/Research/Quantum-Synthesizer/.venv/bin/activate
        uv add -r python/requirements.txt
    fi

    # Start backend in background
    echo "🔧 Starting Node.js backend server..."
    npm start &
    BACKEND_PID=$!
    cd ..
}

# Function to start Python backend
start_python_backend() {
    echo "🐍 Setting up Python backend..."
    cd backend_python
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        echo "Creating Python virtual environment..."
        #python3 -m venv venv
        uv sync
    fi
    
    # Activate virtual environment
    source /home/nandhan/work/ME/.venv/bin/activate

    
    # Install dependencies
    echo "Installing Python dependencies..."
    uv pip install -r requirements.txt
    
    # Start Python backend
    echo "Starting Python backend engine..."
    uv run  main.py &
    BACKEND_PID=$!
    cd ..



}

# Choose backend implementation
choose_backend

# Start backend based on choice
case $BACKEND_TYPE in
    "python")
        start_python_backend
        ;;
    *)
        start_nodejs_backend
        ;;
esac

# Wait for backend to start
sleep 5

# Install frontend dependencies
echo "Installing frontend dependencies..."
cd main-src-UI
if [ ! -d "node_modules" ]; then
    npm install
fi

# Start frontend
echo "Starting frontend server..."
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "Q-VEDHA Platform is starting up!"
echo ""
echo "Access Points:"
echo "   Frontend: http://localhost:3000"
if [ "$BACKEND_TYPE" = "python" ]; then
    echo "   Backend:  http://localhost:5000 (Python - Enhanced)"
    echo "   Protein Folding: http://localhost:5001"
    echo "   IonQ Service: http://localhost:5002"
    echo "   Health:   http://localhost:5000/api/health"
    echo ""
    echo "🚀 Enhanced Features Active:"
    echo "   ✓ Qiskit quantum computing framework"
    echo "   ✓ Real quantum hardware support (IonQ)"
    echo "   ✓ Advanced VQE and QAOA algorithms"
    echo "   ✓ Improved scientific computing performance"
    echo "   ✓ FastAPI with automatic documentation"
    echo "   📚 API Docs: http://localhost:5000/docs"
else
    echo "   Backend:  http://localhost:3001 (Node.js - Original)"
    echo "   Health:   http://localhost:3001/api/health"
    echo ""
    echo "📦 Standard Features Active:"
    echo "   ✓ Original Node.js implementation"
    echo "   ✓ Quantum simulation"
    echo "   ✓ Full API compatibility"
fi
echo ""
echo "⚠️  Research Use Only - Not for clinical diagnosis"
echo ""
echo "🧪 To test the system:"
if [ "$BACKEND_TYPE" = "python" ]; then
    echo "   Python backend: cd backend_python && python test_conversion.py"
else
    echo "   Node.js backend: python3 test_system.py"
fi
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
cleanup() {
    echo ""
    echo "🛑 Stopping services..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "   ✓ Backend server stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "   ✓ Frontend server stopped"
    fi
    
    # Deactivate Python virtual environment if it was activated
    if [ "$BACKEND_TYPE" = "python" ] && [ ! -z "$VIRTUAL_ENV" ]; then
        deactivate 2>/dev/null || true
        echo "   ✓ Python environment deactivated"
    fi
    
    echo "🏁 Q-VEDHA Platform stopped"
    exit 0
}

trap cleanup SIGINT SIGTERM
wait
