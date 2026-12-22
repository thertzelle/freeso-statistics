# Sunrise Crater statistical report

Computed from the FreeSO archive, release v1. Server data runs to December 2024.

## Source

- Client manifest: `Content/ArchiveCities/FreeSO Archive/archive.ini`, key `ZipLocation` = `http://freeso.org/redirect/SunriseCraterArchive`
- That address returns signed JSON, read by `RequestZipManifest` in `tso.client/Utils/ArchiveServerFactory.cs`
- Direct download: https://github.com/riperiperi/FSO.Archive/releases/download/v1/archive_v1.zip (1,714,276,190 bytes)
- SHA-256 (base64): `0R/2NVevLIzmDL9wL7VdjNaZYk7oHoUwsyrHd2rKckg=`. Hash, size and RSA signature all verified.
- The game was not launched. The database was opened read-only and immutable. An installed copy that has been played is not pristine, so it was not used.

## Format

- `fsoarchive.db`: SQLite, 943,546,368 bytes. Main tables: `fso_avatars`, `fso_lots`, `fso_objects`, `fso_relationships`, `fso_roommates`, `fso_joblevels`, `fso_outfits`, `fso_object_attributes`.
- `Lots/<hex id>/state_N.fsov`: gzip-compressed binary property saves (`FSOv`, versions 17 to 39) holding terrain, walls, floors, roofs and object state. All 14,397 current saves parsed. `hollow.fsoh`, `thumb.fsof` and `thumb.png` sit beside them.
- `Objects/<hex id>/*.dat`: object plugin data, such as signs. Not analyzed, because it can contain private text.
- Avatars: ordinary columns, plus a 32-byte `motive_data` blob.
- Historical leaderboards: `fso_archive_top100` (visitor minutes per lot) and `fso_archive_top100_avatar` (minutes per Sim), rebuilt from server logs by the archivists. The original `fso_lot_top_100` is empty.

## Totals

| Measure | Value |
|---|---|
| Characters | 130,654 |
| of which staff | 52 |
| Properties | 14,397 |
| Objects | 4,443,093 |
| Distinct item types | 1,486 |
| Floor tiles | 15,478,539 |
| Finished wall faces | 4,722,287 |
| Relationship records | 5,517,447 |

## Wealth

Staff are Sims with `moderation_level` of 1 or more, plus three `[SERVO]` Sims without a level. They hold 35.5% of all Simoleons.

| Measure | Players | Everyone |
|---|---|---|
| Sims | 130,602 | 130,654 |
| Currency held by Sims | §3,102,107,093 | §4,809,037,878 |
| Mean | §23,752 | §36,807 |
| Median | §111 | §111 |
| 10th percentile | §0 | §0 |
| 25th percentile | §0 | §0 |
| 50th percentile | §111 | §111 |
| 75th percentile | §6,300 | §6,323 |
| 90th percentile | §23,840 | §23,945 |
| 95th percentile | §63,340 | §63,873 |
| 99th percentile | §355,906 | §366,067 |
| 99.9th percentile | §2,231,510 | §2,354,560 |
| Millionaires | 430 | 456 |
| Gini coefficient | 0.9365 | 0.9587 |
| Share held by top 1% | 58.11% | 72.66% |
| Share held by top 10% | 90.1% | 93.6% |
| Sims with §0 | 57,619 | 57,623 |

Another §103,289,089 sits inside objects. Adding it gives a total currency supply of §4,912,326,967.

| Balance | Players | Everyone |
|---|---|---|
| §0 | 57,619 | 57,623 |
| §1–999 | 23,535 | 23,535 |
| §1k–5k | 14,651 | 14,652 |
| §5k–10k | 7,201 | 7,201 |
| §10k–25k | 14,915 | 14,916 |
| §25k–50k | 4,812 | 4,813 |
| §50k–100k | 3,400 | 3,400 |
| §100k–250k | 2,585 | 2,590 |
| §250k–500k | 978 | 979 |
| §500k–1M | 476 | 489 |
| §1M–10M | 412 | 434 |
| §10M+ | 18 | 22 |

### 100 richest players

| Rank | Sim | Simoleons |
|---|---|---|
| 1 | Professor Moriarty | 101,523,890 |
| 2 | Teardrop | 48,681,530 |
| 3 | Dane Edwards | 36,084,698 |
| 4 | Patience | 30,662,619 |
| 5 | Grigor | 23,018,375 |
| 6 | Tyron | 21,526,193 |
| 7 | Ben Overbich | 21,397,958 |
| 8 | Avery Brantley | 21,108,688 |
| 9 | Gabriella Oakleigh | 19,548,301 |
| 10 | TrevorTJ | 17,033,003 |
| 11 | Philly | 16,982,441 |
| 12 | WendyM | 16,386,297 |
| 13 | Tokumei | 15,757,995 |
| 14 | Jessie Storm | 15,137,172 |
| 15 | xxRCxx | 14,395,999 |
| 16 | Emilio Gaviria | 13,753,068 |
| 17 | Adi | 11,396,437 |
| 18 | Babra Major | 10,440,025 |
| 19 | Abraxas Metatron | 9,860,929 |
| 20 | Sophia wang | 9,051,290 |
| 21 | Taylor Ross | 8,395,556 |
| 22 | Jan Michael Vincent | 8,080,703 |
| 23 | Ronley | 8,080,125 |
| 24 | Xeena | 7,894,712 |
| 25 | Miya Hart | 7,621,489 |
| 26 | LollaH | 7,238,488 |
| 27 | Davis Jones | 6,548,626 |
| 28 | Alexiie | 6,545,553 |
| 29 | Camytu | 6,488,343 |
| 30 | The Dark One | 6,172,020 |
| 31 | Buddy Roy | 5,826,606 |
| 32 | Breezey | 5,130,820 |
| 33 | Bella  Rae | 5,122,446 |
| 34 | Highness Princess Helena | 5,094,535 |
| 35 | Reide | 5,086,407 |
| 36 | Kerz Le Ton | 5,002,259 |
| 37 | gijoebow | 4,949,237 |
| 38 | SpecialK | 4,917,918 |
| 39 | Alena G Russell | 4,891,430 |
| 40 | Kennedi | 4,843,663 |
| 41 | Hustle | 4,814,397 |
| 42 | Euni | 4,758,494 |
| 43 | Aislinne | 4,725,940 |
| 44 | issue | 4,690,877 |
| 45 | Johnny Rocket | 4,648,019 |
| 46 | Kirsty bonnie | 4,598,438 |
| 47 | Xiomara | 4,442,131 |
| 48 | Magd Merza | 4,423,380 |
| 49 | Sid Rennie | 4,251,131 |
| 50 | Ryk | 4,182,525 |
| 51 | Peanut | 4,136,262 |
| 52 | Mobster Wannabe | 4,023,172 |
| 53 | Jay Wiseman | 3,999,520 |
| 54 | Yunau | 3,980,564 |
| 55 | emonovalynn | 3,951,412 |
| 56 | Odda Bing | 3,919,653 |
| 57 | Andrea Rose | 3,916,338 |
| 58 | Candylicious | 3,906,909 |
| 59 | lexxi | 3,850,373 |
| 60 | Brother Bear | 3,838,451 |
| 61 | Bella Rae | 3,769,064 |
| 62 | Addyi | 3,720,157 |
| 63 | MollyBear | 3,716,047 |
| 64 | Machina | 3,657,906 |
| 65 | Amelia Rivera | 3,564,043 |
| 66 | Sorta | 3,518,807 |
| 67 | Eternity | 3,515,138 |
| 68 | Ranjit | 3,397,540 |
| 69 | Vivianne | 3,390,117 |
| 70 | Joanie Charm | 3,360,381 |
| 71 | Rayne Storm | 3,351,550 |
| 72 | Annaroni | 3,297,364 |
| 73 | moonlite | 3,255,508 |
| 74 | Dizzi | 3,229,953 |
| 75 | Megan C | 3,226,798 |
| 76 | Jaay | 3,224,413 |
| 77 | Jennifer Leigh | 3,183,355 |
| 78 | Deetra | 3,177,102 |
| 79 | Playa | 3,172,515 |
| 80 | Jacinda | 3,137,765 |
| 81 | Bradley | 3,046,248 |
| 82 | MeeSOFreeSO | 3,017,936 |
| 83 | nttGeorge | 3,011,229 |
| 84 | Rex Actual | 3,010,830 |
| 85 | Thess | 3,007,240 |
| 86 | nttChris | 3,000,261 |
| 87 | tesade | 2,936,512 |
| 88 | Jesssy | 2,932,240 |
| 89 | Lilacbunny | 2,911,204 |
| 90 | Bugsly | 2,910,090 |
| 91 | Suki | 2,875,360 |
| 92 | Broken | 2,852,827 |
| 93 | Meowlody Pond | 2,839,578 |
| 94 | Geoffrey Simmons | 2,820,000 |
| 95 | Tragic Clone | 2,812,924 |
| 96 | Devotion | 2,791,823 |
| 97 | Jenny Knight | 2,786,555 |
| 98 | Matt | 2,783,632 |
| 99 | Bunny Smiles | 2,757,117 |
| 100 | Deathblade | 2,734,679 |

### 10 richest including staff

| Rank | Sim | Simoleons |
|---|---|---|
| 1 | Véliocasse | 1,001,591,640 |
| 2 | \[MOD] Fawn | 499,402,967 |
| 3 | Professor Moriarty | 101,523,890 |
| 4 | \[EVENT] jwofles | 99,928,150 |
| 5 | Teardrop | 48,681,530 |
| 6 | Dane Edwards | 36,084,698 |
| 7 | Patience | 30,662,619 |
| 8 | Grigor | 23,018,375 |
| 9 | Tyron | 21,526,193 |
| 10 | Ben Overbich | 21,397,958 |

## Most valuable properties

Stored value of placed objects plus catalog price of floors and wallpaper. Land is not included.

| Rank | Property | Owner | Value |
|---|---|---|---|
| 1 | Beach Boutique | Zara | §9,653,407 |
| 2 | SixtyNine Discount | Tragic Hoe | §8,475,390 |
| 3 | One Stop Shop | Philly | §8,319,882 |
| 4 | The Urban Cowboy Shop | Jay West | §8,312,975 |
| 5 | M O M Inc | Sophia wang | §7,486,909 |
| 6 | Pets, Crafts and Stuff | Piper | §7,393,884 |
| 7 | CHANEL | Robert Muldoon | §7,055,917 |
| 8 | GOLDEN THRIFT MART | Klutzy | §6,961,364 |
| 9 | Temple of No Return | MattyS | §6,816,836 |
| 10 | Stockingham Mall | Gabriella Oakleigh | §6,477,244 |
| 11 | Castle Wares | Xeena | §6,313,897 |
| 12 | EMO'S | emonovalynn | §5,955,041 |
| 13 | AMC GameShop | JasyM | §5,738,734 |
| 14 | Chompers Fancy Yardsale | Young Chompers | §5,650,785 |
| 15 | Simoleon Saver | Narnia Beeswax | §4,725,021 |
| 16 | Specific Shopping Spree | Brother Bear | §4,658,826 |
| 17 | The Shoppin Shack | Oz Tralia | §4,575,141 |
| 18 | Lost Heaven Plaza | Dutchie | §4,501,841 |
| 19 | The GALLERY | MichelleD | §4,493,068 |
| 20 | Chesters Mall | Bienchen | §4,454,640 |
| 21 | Stay Classy | omolsen | §4,113,396 |
| 22 | Starry Night Market | Minxxy | §3,970,129 |
| 23 | Tutti Frutti | Suki | §3,892,328 |
| 24 | Zion | Abraxas Metatron | §3,824,690 |
| 25 | Disco Crack House Shops | Trickeydickey | §3,817,348 |

## Highest-skilled players

| Rank | Sim | Total skill points |
|---|---|---|
| 1 | Brother Bear | 125.9 |
| 2 | Raeven | 125.53 |
| 3 | Aurora | 124.87 |
| 4 | Jen E | 124.31 |
| 5 | Tiger | 123.44 |
| 6 | Countess Elizabeth | 122.56 |
| 7 | Quickfix Randy | 122.0 |
| 8 | Werben | 121.98 |
| 9 | Salieri | 121.98 |
| 10 | Gavin Carnage | 121.97 |
| 11 | Dead Reckoning | 121.88 |
| 12 | Elli Vanmoer | 121.86 |
| 13 | Luanii | 121.75 |
| 14 | Mythica | 121.73 |
| 15 | Ria | 121.69 |
| 16 | Zylly | 121.57 |
| 17 | ANITA POUNDIN | 121.39 |
| 18 | Trish | 121.26 |
| 19 | MythicRose | 121.17 |
| 20 | Innkeeper Melika | 121.09 |
| 21 | Bad Fur Day | 121.0 |
| 22 | Marcelle Delgado | 120.99 |
| 23 | Sailor Moon | 120.99 |
| 24 | Angel Mist | 120.99 |
| 25 | Sagat | 120.99 |

## Jobs

Restaurant and robot factory rounds award 2 XP each. Nightclub pay per round was not confirmed.

| Rank | Sim | Career XP, all jobs |
|---|---|---|
| 1 | Professor Moriarty | 31,645 |
| 2 | BlackDragon | 12,585 |
| 3 | Grigor | 12,390 |
| 4 | Jessie Storm | 12,111 |
| 5 | AngelicaSmiles | 12,069 |
| 6 | Nanette | 10,293 |
| 7 | WendyM | 8,927 |
| 8 | Reaganomics Lamborghini | 7,608 |
| 9 | Thuy | 6,800 |
| 10 | Alexiie | 6,778 |
| 11 | Sunny | 6,413 |
| 12 | Jazmine | 6,380 |
| 13 | Samuli | 6,222 |
| 14 | Tragic Clone | 6,163 |
| 15 | Tandee | 5,913 |
| 16 | Angel Mist | 5,561 |
| 17 | Ray Storm | 5,157 |
| 18 | Rayne Storm | 5,132 |
| 19 | Sparkling | 4,670 |
| 20 | Remi Hutton | 4,523 |
| 21 | Deetra | 4,376 |
| 22 | Miya Hart | 4,352 |
| 23 | Mia Tyler | 4,303 |
| 24 | Bryan Wheat | 4,263 |
| 25 | Fuzzy Wuzzy | 4,252 |

## Friends and enemies

| Rank | Sim | Friends (60 or higher) |
|---|---|---|
| 1 | Patience | 3,739 |
| 2 | Rainbow Brite | 3,124 |
| 3 | Blaze | 2,746 |
| 4 | Meowlody Pond | 2,525 |
| 5 | Nilda | 2,412 |
| 6 | Shug | 2,355 |
| 7 | Bethany Night | 2,262 |
| 8 | Teardrop | 2,227 |
| 9 | BLUEGIRL | 2,155 |
| 10 | Rosco P Coattrain | 2,009 |

| Rank | Sim | Enemies (below 0) |
|---|---|---|
| 1 | Curtis E Bear | 107 |
| 2 | Vergille De Castillo | 79 |
| 3 | Victoriana | 71 |
| 4 | Beyotch | 59 |
| 5 | Alonzo | 53 |
| 6 | Felicity The Vampire | 52 |
| 7 | Gion | 48 |
| 8 | Jini | 39 |
| 9 | Marcelle Delgado | 35 |
| 10 | Sparkling | 34 |

## History

All columns count surviving records, so earlier years are understated.

| Year | Sims created | Lots created | Bulletin posts | Sims last seen | Lots last saved |
|---|---|---|---|---|---|
| 2017 | 35,268 | 4,474 | 0 | 18,550 | 2,166 |
| 2018 | 19,441 | 1,937 | 0 | 12,165 | 1,379 |
| 2019 | 18,122 | 1,792 | 197 | 10,680 | 1,440 |
| 2020 | 21,584 | 2,113 | 183 | 13,598 | 1,741 |
| 2021 | 12,153 | 1,304 | 64 | 8,612 | 1,447 |
| 2022 | 11,810 | 1,217 | 60 | 8,214 | 1,539 |
| 2023 | 7,566 | 910 | 37 | 6,432 | 1,650 |
| 2024 | 4,709 | 631 | 51 | 5,985 | 2,950 |

## Limitations

- **Accounts:** every Sim was moved to user 1. Multi-Sim ownership cannot be recovered. 208 lots house exactly three Sims created within a day of each other, which is suggestive but not proof.
- **Bans:** ban tables were emptied. No banned Sim or account can be identified.
- **Cleared tables:** transactions, lot visits, visit totals, daily top 100, bonuses, inbox, bookmarks, election votes and candidates, admit lists, login records.
- **Concurrent population:** not recorded. Activity is inferred from creation dates, relationship dates, save dates and total visitor minutes.
- **Visitor minutes** leave out roommates on their own lot, except on community lots, and depend on the logs available.
- **Deleted Sims:** 133,821 issued ID numbers have no Sim. 689,154 objects have no owner.
- **Relationships** between -5 and 5 were trimmed.
- **Edited record:** Véliocasse (staff) has an April 2026 creation date. Neighboring IDs were created on April 16, 2022.
- **Job outliers:** 4 records of 30,000 XP or more sit near the 16-bit limit and are left out.
- **Job lots:** visits to specific job lots were not kept. Per-lot XP is estimated from promotion thresholds.
- **Lot dates:** 19 lots have no valid creation date. 85 lots have only post-shutdown saves, so their last use is unknown.
- **Tiles:** saves do not record who placed them. Credit goes to the lot.
