#!/usr/bin/env bash

set -e  # Exit immediately if a command exits with a non-zero status

if [ -n "$SUDO_USER" ]; then
    ACTUAL_USER="$SUDO_USER"
    USER_HOME=$(getent passwd "$ACTUAL_USER" | cut -d: -f6)
else
    ACTUAL_USER="$(whoami)"
    USER_HOME="$HOME"
fi

# Move to the directory containing this script
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# If executed with sudo, rerun the Python setup as the actual user
if [ "$(id -u)" -eq 0 ] && [ -n "$SUDO_USER" ]; then
    echo "Switching to user $ACTUAL_USER..."
    exec sudo -u "$ACTUAL_USER" \
        env HOME="$USER_HOME" \
        PATH="$USER_HOME/.local/bin:$USER_HOME/.cargo/bin:$PATH" \
        bash "$SCRIPT_DIR/$(basename "$0")"
fi

echo "=================================="
echo " Python project setup"
echo "=================================="

# Check Python
if ! command -v python3 &> /dev/null; then  # Check if python3 command exists
    echo "ERROR: Python 3 is not installed."
    exit 1
fi

echo "[1/5] Checking Python..."
python3 --version

# Check and install venv support
if ! python3 -m venv --help &> /dev/null; then
    echo "[2/5] Installing Python venv support..."
    sudo apt update
    sudo apt install -y python3-venv python3-pip
else
    echo "[2/5] Python venv is available."
fi

# install HW dependencies
sudo apt install -y \
    python3-dev \
    swig \
    liblgpio-dev #\
    #python3-lgpio \
    #python3-gpiozero

export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
if ! uv --version &> /dev/null; then
    echo "[3/5] Installing uv..."
    sudo -u $ACTUAL_USER env HOME=$USER_HOME wget -O- https://astral.sh/uv/install.sh | sh
    if ! grep -qF 'export PATH="$HOME/.local/bin:$PATH"' ~/.bashrc; then
        echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    fi
    export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
    source $USER_HOME/.bashrc
    if ! uv --version &> /dev/null; then
        echo "ERROR: uv installation or path failed. PLESAE restart the shell and run setup.sh again."
        exit 1
    fi
else
    echo "[3/5] uv is already installed."
fi

# Create virtual environment if necessary
if [ ! -f "pyproject.toml" ]; then
    echo "[4/5] Initializing uv project..."
    uv init --bare
else
    echo "[4/5] Existing pyproject.toml found. Skipping initialization."
fi

if ! grep -q '^export GPIOZERO_PIN_FACTORY=lgpio$' ~/.bashrc; then
    echo 'export GPIOZERO_PIN_FACTORY=lgpio' >> ~/.bashrc
fi

# Install requirements
uv venv --system-site-packages
uv sync


echo "=================================="
echo " Setup completed successfully!"
echo "=================================="