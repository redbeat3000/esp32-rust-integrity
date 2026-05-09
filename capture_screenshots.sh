#!/bin/bash

# Ensure we're in the assignment directory
cd /home/sudoapex/.gemini/antigravity/scratch/esp32-assignment

# Part 1 Simulation
echo "Starting wokwi-server for Part 1 (no_std)..."
cd part1_nostd
wokwi-server > ../wokwi1.log 2>&1 &
WOKWI_PID=$!
cd ..

# Wait for server to be ready
sleep 5
echo "Capturing Part 1 screenshot..."
NODE_PATH=./node_modules PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome node screenshot.js http://localhost:9012 part1_real.png

echo "Killing wokwi-server (PID: $WOKWI_PID)..."
kill $WOKWI_PID
sleep 2

# Part 2 Simulation
echo "Starting wokwi-server for Part 2 (std)..."
cd part2_std
wokwi-server > ../wokwi2.log 2>&1 &
WOKWI_PID=$!
cd ..

# Wait for server to be ready
sleep 5
echo "Capturing Part 2 screenshot..."
NODE_PATH=./node_modules PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome node screenshot.js http://localhost:9012 part2_real.png

echo "Killing wokwi-server (PID: $WOKWI_PID)..."
kill $WOKWI_PID

echo "Done generating real screenshots."
