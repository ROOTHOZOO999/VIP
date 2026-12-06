
#!/data/data/com.termux/files/usr/bin/bash
# DGXEONHOZOOMD - PYTHON + CLOUDFLARE INSTALLER

set -e

clear
echo "======================================"
echo "       DGXEONHOZOOMD INSTALLER"
echo "    PYTHON MODULE + CLOUDFLARED"
echo "======================================"

# Detect environment
if [ -d "/data/data/com.termux/files" ]; then
    PLATFORM="termux"
else
    PLATFORM="linux"
fi

echo "[1] Detecting platform: $PLATFORM"

# Install system packages
if [ "$PLATFORM" = "termux" ]; then
    pkg update -y
    pkg install -y python python-pip curl wget cloudflared
else
    if [ "$(id -u)" != "0" ]; then
        echo "ERROR: Jalankan Bash sebagai root untuk install system packages."
        echo "Command: su -c 'bash install.sh'"
        exit 1
    fi

    apt-get update
    apt-get install -y python3 python3-venv python3-pip curl wget ca-certificates gnupg

    # Official Cloudflare repository
    install -d -m 0755 /usr/share/keyrings

    curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg \
      -o /usr/share/keyrings/cloudflare-main.gpg

    echo "deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main" \
      > /etc/apt/sources.list.d/cloudflared.list

    apt-get update
    apt-get install -y cloudflared
fi

echo "[2] Creating Python virtual environment..."

python3 -m venv .venv
source .venv/bin/activate

echo "[3] Installing Python modules..."

python -m pip install --upgrade pip
python -m pip install requests flask

echo "[4] Testing imports..."

python -c "
import re, os, sys, json, time, random, string
import shutil, threading, subprocess, requests
from urllib.parse import urlparse
from flask import Flask, request, jsonify, Response
print('ALL MODULES IMPORT SUCCESS')
"

echo "[5] Checking Cloudflare..."

cloudflared --version

echo "======================================"
echo "       INSTALLATION COMPLETE"
echo "======================================"

if [ ! -f "ban.py" ]; then
    echo "[ERROR] File ban.py tidak ditemukan!"
    exit 1
fi

echo "[6] Running ban.py..."
python ban.py
