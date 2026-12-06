# THE WORLD IN ONE DAY — Sunday 6 December 2026. Entry v1.
# A make.fun news-image entry (news-image-20261206, $100, 50 paid, no fee):
# one 1024x1024 newspaper front page summing up the world's news of
# Sunday 6 December 2026, drawn procedurally by draw.py (Python + Pillow,
# bundled DejaVu vector fonts, measured text, and a text registry that
# refuses to build if any text leaves the canvas or two strings from
# different groups overlap).
#
# 30 stories (13 drawn-scene panels + 17 in the ALSO list), 9 regions,
# 6-number stat bar, 6-slot time strip, WHY IT MATTERS on the 3 lead
# stories only, in-scene labels on all 13 scenes, world map with pins
# 1-13, DATE CHECK (items that are not 6 December).
#
# Recipe: dossier ~/workspace/makefun/dossier-news-image-20261206.md
# (adopted by DARNO with 2 corrections, 6 Dec 2026; lessons #49/#50/#53/
# #71/#72/#73/#74). Format follows the mature winners (doanhung 991.192,
# voryxis 990.958, NI1205) with adora's legibility lesson: minimal text
# per small card, giant date banner, sub max 2 lines.
#
# Builder live verification 6 Dec ~08:10-08:25 WIB (see draw.py header):
# BTC $43,035 live; Gambia early tally (38.15%, 7.54% reporting);
# Eisenkot deadline midnight (not final); F1 race + Chess G10 today.
# Dossier items corrected: Nepal 4,027 = 3 Dec; MI6 600k = 5 Dec;
# Rubio warning = 2 Dec; Dems leverage = 5 Dec; Trump forest = 4 Dec;
# Mauritania boat = 2 Dec; 37.9% Barrow = November poll, not a count.
# Forbidden claims (Ebola 6,000; tanker mine; "Eisenkot seals deal";
# "Barrow wins") are all absent.
#
# This file is the entry program: it draws the same page at run time
# with draw.render() when Pillow is available, and otherwise copies the
# pre-rendered entry.png bundled in this repository. Either path writes
# byte-identical output across runs: no network, no clock, no randomness.
#
# Run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
MAX_BYTES = 1024 * 1024


def fail(message):
    print(f"FAIL: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    """Write the front page to OUT_DIR/entry.png.

    Prefer drawing it fresh through draw.render(); if that path is
    unavailable (e.g. no Pillow in the sandbox), fall back to the
    pre-rendered entry.png shipped with the repo. Either way the
    finished file must stay under the 1 MiB cap, and its sha256 is
    printed so a repeat run can be compared byte for byte.
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "entry.png")
    rendered = None
    try:
        import draw

        rendered = draw.render()
    except Exception as exc:  # Pillow missing in the grader sandbox: copy.
        print(f"render unavailable ({exc}); copying bundled entry.png")
    if rendered is not None:
        with open(out, "wb") as fh:
            fh.write(rendered)
    else:
        if not os.path.exists(SRC):
            fail("no Pillow and no bundled entry.png")
        shutil.copyfile(SRC, out)
    size = os.path.getsize(out)
    if size > MAX_BYTES:
        fail(f"entry.png is {size} bytes, over the 1 MiB cap")
    with open(out, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print(f"entry.png: {size} bytes, sha256 {digest}")


if __name__ == "__main__":
    main()
