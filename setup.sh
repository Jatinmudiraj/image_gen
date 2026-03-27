#!/bin/bash

# Configuration and Environment Setup Script for Anime/Manhwa Image Generator
# Author: Jatin Mudiraj (via Antigravity AI)

# Color Codes
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}--- Starting Environment Setup for Image Generator ---${NC}"

# 1. Check Python installation
if ! command -v python3 &> /dev/null
then
    echo -e "${RED}Error: Python3 is not installed.${NC} Please install it."
    exit 1
fi

# 2. Check for Pip
if ! command -v pip &> /dev/null
then
    echo -e "${RED}Error: pip is not installed.${NC}"
    exit 1
fi

# 3. Create a Virtual Environment (if it doesn't exist)
if [ ! -d "img_env" ]; then
    echo "Creating virtual environment 'img_env'..."
    python3 -m venv img_env
fi

# 4. Activate venv locally for installation
source img_env/bin/activate

# 5. Install Dependencies (requires significant GPU-ready libraries)
echo "Installing heavy dependencies (torch, diffusers, etc.)..."
pip install --upgrade pip
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
else
    # Core dependencies for SDXL
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
    pip install diffusers transformers accelerate xformers
fi

# 6. Create Necessary Directories
echo "Setting up project folders..."
mkdir -p output
mkdir -p models
mkdir -p offload

# 7. Check for prompts.txt
if [ ! -f "prompts.txt" ]; then
    echo "Creating sample prompts.txt..."
    echo "A majestic mountain with a crystal lake, manhwa style" > prompts.txt
    echo "Close up of a fantasy warrior, detailed face focus, anime style" >> prompts.txt
fi

echo -e "${GREEN}--- Setup Complete! ---${NC}"
echo "To begin generating, run:"
echo -e "${GREEN}source img_env/bin/activate${NC}"
echo "Then update your prompts.txt and run:"
echo -e "${GREEN}python gen.py${NC}"
