#!/bin/bash
# run_all.sh


mkdir -p logs

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
LOG="logs/combined_events_${TIMESTAMP}.csv"

# CSV-Header einmal ganz oben in die Date schreiben
echo "time_ms,case_id,event" > "$LOG"

echo "=============================================="
echo "Starting both hubs. Combined Event Log:"
echo "$LOG"
echo "=============================================="

echo "Testing connection and sending ping (beep) to Hub 1 (G2_CB)..."
python3 -m pybricksdev run -n "G2_CB" ble ping.py

echo "Testing connection and sending ping (beep) to Hub 2 (fourtwins1)..."
python3 -m pybricksdev run -n "fourtwins1" ble ping.py

echo "Pings successful. Starting the main programs for logging..."

export PYTHONUNBUFFERED=1

python3 -m pybricksdev run -n "G2_CB" ble HUB1.py \
| grep --line-buffered -E '^[0-9]+,' \
| tee -a "$LOG" &

PID1=$!

sleep 2

python3 -m pybricksdev run -n "fourtwins1" ble hub2_v4.py \
| grep --line-buffered -E '^[0-9]+,' \
| tee -a "$LOG" &

PID2=$!

wait $PID1 $PID2
