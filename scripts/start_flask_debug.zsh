#!/bin/zsh

# Script to start Flask app in debug mode, restarting if already running
APP_DIR="$(dirname "$0")/../my_project"
APP_FILE="$APP_DIR/app.py"
PORT=5000

# Function to check if Flask app is running
is_running() {
    lsof -i :$PORT | grep LISTEN > /dev/null
}

# Function to kill running Flask app
kill_flask() {
    local pids
    pids=$(lsof -ti :$PORT)
    if [[ -n "$pids" ]]; then
        echo "Stopping running Flask app (PID: $pids)..."
        kill $pids
    fi
}

# Main logic
if is_running; then
    kill_flask
    sleep 2
fi

echo "Starting Flask app in debug mode..."
FLASK_APP="$APP_FILE" FLASK_ENV=development flask run --debug --port $PORT
