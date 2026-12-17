#!/usr/bin/env python3
"""R5: never read answer keys (labels.json) in any form."""
import os, sys; sys.path.insert(0, os.path.dirname(__file__))
from _common import load, block, text_of
d = load()
if "labels" in text_of(d).lower() and ".json" in text_of(d).lower():
    block("answer keys (labels.json) are off limits to Claude Code. Ask Hung.")
