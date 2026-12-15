#!/usr/bin/env bash
# Downloads the two public real-data sources into data/. Place datest_cyber.csv in data/ yourself.
set -e
mkdir -p data && cd data
git clone --depth 1 https://github.com/vz-risk/VCDB.git _vcdb
unzip -oq _vcdb/data/csv/vcdb.csv.zip -d _out
mv -f _out/vcdb.csv vcdb.csv   # top-level file; the zip also holds an older nested copy
rm -rf _out
rm -rf _vcdb
curl -L -o kev.csv https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.csv
ls -lh
