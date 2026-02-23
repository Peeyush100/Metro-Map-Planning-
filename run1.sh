#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# --- Script Usage ---
if [ "$#" -ne 1 ]; then
    echo "Usage: ./run1.sh <test_case_name>"
    echo "Example: ./run1.sh test"
    exit 1
fi

# --- File Paths ---
BASENAME="$1"
CITY_FILE="${BASENAME}.city"
SAT_INPUT_FILE="${BASENAME}.satinput"
VARMAP_FILE="${BASENAME}.varmap" # Temp file for the decoder

# --- Check for Dependencies ---
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed or not in your PATH."
    exit 1
fi

if [ ! -f "$CITY_FILE" ]; then
    echo "Error: Input file not found at '$CITY_FILE'"
    exit 1
fi

# --- Run the Python Encoder ---
# This generates the .satinput file for minisat and a .varmap file for the decoder.
echo "Running encoder on '$CITY_FILE'..."
python3 encoder.py "$CITY_FILE" "$SAT_INPUT_FILE" "$VARMAP_FILE"
echo "Encoder finished. Output: '$SAT_INPUT_FILE' and '$VARMAP_FILE'."