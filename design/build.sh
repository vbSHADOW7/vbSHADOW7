#!/bin/sh
# Rebuild every graphic in ../assets. Planets only need re-rendering if planets/ changes.
set -e
cd "$(dirname "$0")"
[ "$1" = "--planets" ] && python3 planets/render.py
python3 hero.py
python3 panels.py
python3 cards.py
python3 extras.py
