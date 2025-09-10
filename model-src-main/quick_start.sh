#!/bin/bash

echo "Starting Q-VEDHA"
echo "Connecting to IONQ Provider"
sleep 3

echo "Implementing core start scripts..."

# Install Python dependencies
#echo "🐍 Installing Python dependencies..."
echo "Starting UV server"

source /home/nandhan/work/oth/Research/Quantum-Synthesizer/.venv/bin/activate

uv add -r python/requirements.txt

# Start backend in background
echo "🔧 Starting backend server..."
npm start &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Install frontend dependencies
echo "🎨 Installing frontend dependencies..."
cd ../main-src-UI
if [ ! -d "node_modules" ]; then
    npm install
fi

# Start frontend
echo "🌐 Starting frontend server..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "🎉 Q-VEDHA Platform is starting up!"
echo ""
echo "📍 Access Points:"
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:3001"
echo "   Health:   http://localhost:3001/api/health"
echo ""
echo "⚠️  Research Use Only - Not for clinical diagnosis"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap "echo '🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
