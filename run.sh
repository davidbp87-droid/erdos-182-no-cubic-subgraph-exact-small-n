#!/bin/sh
set -e
cd "$(dirname "$0")"
nice -n 10 python3 solve182.py
nice -n 10 python3 alt182.py
nice -n 10 python3 verify.py
