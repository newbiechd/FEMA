#!/usr/bin/env bash
set -euo pipefail

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --force-reinstall torch --index-url https://download.pytorch.org/whl/cu128
.venv/bin/python -m pip install transformers accelerate safetensors sentencepiece protobuf
