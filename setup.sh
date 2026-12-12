#!/usr/bin/env bash

set -e  // Exit immediately if a command exits with a non-zero status

# Move to the directory containing this script
cd "$(dirname "$0")"

echo "=================================="
echo " Python project setup"
echo "=================================="

# Check Python
if ! command -v python3 &> /dev/null; then  // Check if python3 command exists
    echo "ERROR: Python 3 is not installed."
    exit 1
fi

echo "[1/4] Checking Python..."
python3 --version

# Check and install venv support
if ! python3 -m venv --help &> /dev/null; then
    echo "[2/4] Installing Python venv support..."
    sudo apt update
    sudo apt install -y python3-venv python3-pip
else
    echo "[2/4] Python venv is available."
fi

# Create virtual environment if necessary
if [ ! -d ".venv" ]; then
    echo "[3/4] Creating virtual environment..."
    python3 -m venv .venv
else
    echo "[3/4] Virtual environment already exists."
fi

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
echo "[4/4] Updating pip..."
python -m pip install --upgrade pip

# Install requirements
if [ -f "setup/requirements.txt" ]; then
    echo "Installing requirements..."
    python -m pip install -r setup/requirements.txt
else
    echo "WARNING: setup/requirements.txt not found."
fi

echo "=================================="
echo " Setup completed successfully!"
echo "=================================="

echo "Activate your environment using:"
echo "source .venv/bin/activate"