#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# --- Script Usage ---
if [ "$#" -ne 1 ]; then
    echo "Usage: ./run2.sh <test_case_name>"
    echo "Example: ./run2.sh test"
    exit 1
fi

# --- File Paths ---
BASENAME="$1"
CITY_FILE="${BASENAME}.city"
SAT_OUTPUT_FILE="${BASENAME}.satoutput"
VARMAP_FILE="${BASENAME}.varmap" # Temp file from encoder
METROMAP_FILE="${BASENAME}.metromap"

# --- Check for Dependencies ---
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed or not in your PATH."
    exit 1
fi

# --- Check for required input files ---
if [ ! -f "$CITY_FILE" ] || [ ! -f "$SAT_OUTPUT_FILE" ] || [ ! -f "$VARMAP_FILE" ]; then
    echo "Error: One or more required files are missing."
    echo "Ensure '$CITY_FILE', '$SAT_OUTPUT_FILE', and '$VARMAP_FILE' exist."
    exit 1
fi

# --- Run the Python Decoder ---
# This reads the minisat output and the varmap to produce the final solution.
echo "Running decoder on '$SAT_OUTPUT_FILE'..."
python3 decoder.py "$CITY_FILE" "$SAT_OUTPUT_FILE" "$VARMAP_FILE" "$METROMAP_FILE"
echo "Decoder finished. Final solution written to '$METROMAP_FILE'."