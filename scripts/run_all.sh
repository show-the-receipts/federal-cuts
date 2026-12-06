#!/usr/bin/env bash
# Rebuild every file in data/clean from data/raw. Run from the repository root.
set -euo pipefail
RAW=data/raw; OUT=data/clean
CTX=$RAW/usaspending/contracts/usaid_contracts_fy2025.csv,$RAW/usaspending/contracts/usaid_contracts_fy2026.csv,$RAW/usaspending/contracts/usaid_contracts_fy2027_to_2026-12-02.csv
ATX=$RAW/usaspending/assistance/usaid_assistance_fy2025.csv,$RAW/usaspending/assistance/usaid_assistance_fy2026.csv
mkdir -p $OUT
python scripts/clean_opm.py $RAW/opm $OUT
python scripts/parse_usaid_list.py $RAW/usaid_list/usaid_active_terminated_awards_2025-03.pdf $OUT/usaid_list.csv
python scripts/build_usaid_matched.py $RAW/doge/doge_contracts_2026-12-06.csv $OUT/usaid_list.csv "$CTX" \
  $OUT/usaid_matched.json $OUT/usaid_after.json $RAW/doge/doge_grants_2026-12-06.csv "$ATX"
python scripts/build_usaid_geo.py $OUT/usaid_list.csv "$CTX" "$ATX" $OUT/usaid_awards_geo.json
node scripts/world_shapes.js $OUT/world_110m.json
cp $RAW/doge/doge_grants_2026-12-06.csv $RAW/doge/doge_contracts_2026-12-06.csv $OUT/
