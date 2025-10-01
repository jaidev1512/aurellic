#!/bin/bash

echo "🚀 Starting Aurelic - AI Note-Taking App"

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found!"
    echo "Please create a .env file with your OpenAI API key"
    exit 1
fi

# Install dependencies if needed
echo "📦 Installing dependencies..."
pip install -r requirements.txt
cd frontend && npm install && cd ..

# Start backend
echo "🔧 Starting backend..."
cd app && python main.py &
BACKEND_PID=$!
cd ..

# Start frontend  
echo "🎨 Starting frontend..."
cd frontend && npm start &
FRONTEND_PID=$!
cd ..

echo "✅ Aurelic is running!"
echo "Frontend: http://localhost:3000"
echo "Backend: http://localhost:8000"

# Wait and cleanup on exit
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait 