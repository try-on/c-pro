#!/usr/bin/env bash
set -euo pipefail

# Basic system prep
sudo apt-get update -y
sudo apt-get install -y python3 python3-venv python3-pip curl

# Project setup
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip wheel
pip install -r requirements.txt

echo "Done. Activate venv with: source .venv/bin/activate"