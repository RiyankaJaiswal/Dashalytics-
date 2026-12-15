#!/usr/bin/env bash
set -e
for s in analysis vcdb_comparison vcdb_model vcdb_model_v2 vcdb_text kev_analysis build_star_schema; do
  echo "=== $s ==="; python3 src/$s.py
done
python3 -m pytest -q tests
