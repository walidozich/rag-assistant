#!/bin/bash
# Script to restart the backend server

echo "🔄 Restarting RAG Chatbot Backend..."

# Find and kill the running Python process
echo "Stopping existing server..."
pkill -f "python main.py"
sleep 2

# Start the server
echo "Starting server with updated code..."
cd "$(dirname "$0")"
source venv/bin/activate
python main.py
