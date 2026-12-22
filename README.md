# Sunrise Crater, Counted

## [Explore the site: thertzelle.github.io/freeso-statistics](https://thertzelle.github.io/freeso-statistics/)

A census of FreeSO's Sunrise Crater, which ran from January 2017 to December 2024: 130,654 Sims, 14,397 lots and 4.4 million objects, and who had the most of each.

- **[Objects](https://thertzelle.github.io/freeso-statistics/#/objects)**: the top 10 owners of all 1,486 items
- **[Sims](https://thertzelle.github.io/freeso-statistics/#/sims)**: look up any Sim, plus friends, enemies and skills
- **[Lots](https://thertzelle.github.io/freeso-statistics/#/lots)**: a map of every property, with the most valuable and most visited
- **[Wealth](https://thertzelle.github.io/freeso-statistics/#/wealth)**: the richest Sims and how the money was spread
- **[Jobs](https://thertzelle.github.io/freeso-statistics/#/jobs)**: who worked the most
- **[Floors and walls](https://thertzelle.github.io/freeso-statistics/#/build)**: the most used tiles and wallpaper
- **[Clothing](https://thertzelle.github.io/freeso-statistics/#/wardrobe)**: the most worn heads and outfits
- **[Hidden data](https://thertzelle.github.io/freeso-statistics/#/hidden)**: last-seen dates, event scores, pet names and stashed cash

Prefer to read or work with the numbers? See the [written report](REPORT.md) or the [CSV and JSON files](docs/exports). What the archive leaves out is covered in [method and limits](https://thertzelle.github.io/freeso-statistics/#/about).

## Run it locally

    python3 -m http.server 8000 -d docs

## Rebuild the data

Needs Python 3 only. Put the extracted archive in `archive/extracted` (ignored by git). `names.py` reads item names and prices from a local game install.

    python3 -I tools/parse_lots.py archive/extracted build/lots.json
    python3 -I tools/names.py "<TSOClient folder>" "<FreeSO Content folder>" build/names.json
    python3 -I tools/stats.py archive/extracted build docs/data docs/exports
    python3 -I tools/report.py docs/data REPORT.md

Unofficial fan project, not affiliated with FreeSO, Electronic Arts or Maxis. No game artwork is included.
