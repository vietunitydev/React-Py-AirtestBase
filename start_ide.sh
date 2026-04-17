#!/usr/bin/env bash

# Enable job control & exit on error
set -e

echo "🚀 Starting AirtestBase IDE Environment..."

# 1. Ensure Node.js is available via NVM if needed
export NVM_DIR="$HOME/.nvm"
if [ -s "$NVM_DIR/nvm.sh" ]; then
    . "$NVM_DIR/nvm.sh"
fi

if ! command -v npm &> /dev/null; then
    echo "❌ Error: npm is not installed or not in PATH."
    echo "Please install Node.js (v18 or v20) to run the IDE."
    exit 1
fi

# Add universal ADB paths for macOS/Linux to PATH to prevent 'spawn adb ENOENT'
export PATH="$HOME/Library/Android/sdk/platform-tools:$PATH"
export PATH="$HOME/AppData/Local/Android/Sdk/platform-tools:$PATH"

PROJECT_ROOT="$(pwd)"
WSS_DIR="$PROJECT_ROOT/ws-scrcpy"

# 2. Check and setup ws-scrcpy locally
if [ ! -d "$WSS_DIR" ]; then
    echo "📦 ws-scrcpy not found locally. Cloning into project root..."
    git clone https://github.com/NetrisTV/ws-scrcpy.git "$WSS_DIR"
    cd "$WSS_DIR"
    echo "📦 Installing ws-scrcpy dependencies..."
    npm install
    cd "$PROJECT_ROOT"
fi

# Function to clean up background processes on exit
cleanup() {
    echo ""
    echo "🛑 Stopping all services..."
    # Kill all child processes of this script
    pkill -P $$ 
    exit 0
}

# Trap SIGINT (Ctrl+C) and SIGTERM
trap cleanup SIGINT SIGTERM

echo "==========================================="
echo "📱 1. Starting ws-scrcpy (Port 8000)..."
cd "$WSS_DIR"
# start in background
npm start > /dev/null 2>&1 &
WSS_PID=$!

echo "🖥  2. Starting IDE Server (Port 3001)..."
cd "$PROJECT_ROOT/ide/server"
if [ ! -d "node_modules" ]; then
    npm install
fi
npm start > /dev/null 2>&1 &
SERVER_PID=$!

echo "🌐 3. Starting IDE Client (Port 5173)..."
cd "$PROJECT_ROOT/ide/client"
if [ ! -d "node_modules" ]; then
    npm install
fi
npm run dev > /dev/null 2>&1 &
CLIENT_PID=$!

sleep 2 # wait a moment for ports to bind

echo "==========================================="
echo "✅ All services successfully started!"
echo "   - ws-scrcpy    : http://localhost:8000"
echo "   - IDE Server   : http://localhost:3001"
echo "   - IDE Client   : http://localhost:5173"
echo ""
echo "👉 Open http://localhost:5173 in your browser."
echo "Press Ctrl+C to stop all services."
echo "==========================================="

# Wait for background processes to keep script running
wait $WSS_PID $SERVER_PID $CLIENT_PID
