#!/bin/sh
# Bulk title/abstract discovery. usage: bulk.sh queries.txt
cd "$(dirname "$0")/../tools"; while IFS= read -r q; do python3 search.py bulk 100 "$q" | head -1; done < "$1"
