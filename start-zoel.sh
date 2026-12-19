#!/usr/bin/env bash
# Mac / Linux: start Zoel
cd "$(dirname "$0")" && exec python3 app/zoel_app.py "$@"
