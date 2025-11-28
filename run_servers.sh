#!/bin/bash

echo "Starting Steganography Suite Servers..."
echo

# Function to cleanup background processes on exit
cleanup() {
    echo "Stopping servers..."
    kill $DJANGO_PID $NEXTJS_PID 2>/dev/null
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

echo "Starting Django server..."
python manage.py runserver &
DJANGO_PID=$!

echo "Waiting 3 seconds for Django to start..."
sleep 3

echo "Starting Next.js server..."
cd Frontend && npm run dev &
NEXTJS_PID=$!

echo
echo "Both servers are running..."
echo "Django: http://localhost:8000"
echo "Next.js: http://localhost:3000"
echo
echo "Press Ctrl+C to stop both servers"

# Wait for both processes
wait
