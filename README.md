# Sunrise Crater, Counted

A statistics site for the FreeSO archive. `docs/` is the finished static site, `REPORT.md` is the written report, and `docs/exports/` has the results as CSV and JSON.

## View it locally

    python3 -m http.server 8000 -d docs

## Publish

Push to GitHub, then choose Settings > Pages > Deploy from a branch > `main` and `/docs`.

## Rebuild

Needs Python 3 only. Put the extracted archive in `archive/extracted` (ignored by git). `names.py` reads item names and prices from a local game install.

    python3 -I tools/parse_lots.py archive/extracted build/lots.json
    python3 -I tools/names.py "<TSOClient folder>" "<FreeSO Content folder>" build/names.json
    python3 -I tools/stats.py archive/extracted build docs/data docs/exports
    python3 -I tools/report.py docs/data REPORT.md

Unofficial fan project, not affiliated with FreeSO, Electronic Arts or Maxis. No game artwork is included.
