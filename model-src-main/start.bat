@echo off
echo 🚀 Starting Q-VEDHA Platform...

REM Check if .env exists
if not exist ".env" (
    echo ❌ .env file not found!
    echo Please create .env file with your API keys:
    echo GEM="your_gemini_api_key"
    echo IONQ="your_ionq_api_key" # Optional
    pause
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found! Please install Node.js 18+
    pause
    exit /b 1
)

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.8+
    pause
    exit /b 1
)

echo ✅ Prerequisites check passed

REM Install backend dependencies
echo 📦 Installing backend dependencies...
cd backend
if not exist "node_modules" (
    npm install
)

REM Install Python dependencies
echo 🐍 Installing Python dependencies...
if not exist "python\venv" (
    python -m venv python\venv
)
call python\venv\Scripts\activate.bat
pip install -r python\requirements.txt

REM Start backend
echo 🔧 Starting backend server...
start "Q-VEDHA Backend" cmd /k "npm start"

REM Wait for backend
timeout /t 5 /nobreak >nul

REM Install frontend dependencies
echo 🎨 Installing frontend dependencies...
cd ..\main-src-UI
if not exist "node_modules" (
    npm install
)

REM Start frontend
echo 🌐 Starting frontend server...
start "Q-VEDHA Frontend" cmd /k "npm run dev"

echo.
echo 🎉 Q-VEDHA Platform is starting up!
echo.
echo 📍 Access Points:
echo    Frontend: http://localhost:3000
echo    Backend:  http://localhost:3001
echo    Health:   http://localhost:3001/api/health
echo.
echo ⚠️  Research Use Only - Not for clinical diagnosis
echo.
echo Press any key to exit...
pause >nul