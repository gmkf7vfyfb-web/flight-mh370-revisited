#!/bin/bash
# arg: tag|QI|BM|n1,n2,...
IFS='|' read tag qi bm nn <<< "$1"
cd "/Volumes/Porsche 1TB Backup/MH370-seismic/work"; QI=$qi BM=$bm NS=6000 exec venv/bin/python gate4.py "$tag" "$nn"
