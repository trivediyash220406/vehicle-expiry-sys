#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python seed_db.py
python run.py
