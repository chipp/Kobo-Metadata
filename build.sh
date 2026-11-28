#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p dist
python3 -m zipfile -c 'dist/Kobo Metadata.zip' __init__.py kobo_metadata.py plugin-import-name-kobo_metadata.txt cloudscraper requests requests_toolbelt urllib3 idna certifi
