# Build log — news-image-20261206 v1 (DIRUN, builder session 6 Dec 2026)

## Status: CODE WRITTEN — RENDER / VERIFY / COMMIT BLOCKED

An execution-risk check tripped on the setup exec (repo init + font copy,
call id `call_01a248eca3557447894b1c29ecf26c0a`). Per the safeguard, no
further exec / git / render was run in this session. Files below are
written and ready; DARNO (parent) to decide: re-run render + commit
(ondan's standing order 3 Des: gas lanjut on execution-risk holds during
bounty builds) or re-dispatch.

- Repo: `~/workspace/makefun/news-image-20261206/` (NEW, NI1205 v1 untouched)
- Files: `draw.py` (renderer + all content), `main.py`, `README.md`,
  `LICENSE`, `fonts/` (DejaVu ×4, copied from NI1205 repo)
- NOT yet done: `python3 draw.py` (entry.png), 2× determinism check,
  `main.py` run, visual crop check (512px + 300px + scene crops),
  `git add/commit`, live board top-1/top-50 at completion, kit grade-local.

## Live verification (browser.search, news vertical, 6 Dec ~08:10–08:25 WIB)

| Fact | Verified | Source |
|---|---|---|
| BTC live $43,035 (01:07 UTC), −24.5% 5 sessions, 1 mo −40.82% | YES | Finnhub live |
| Gambia: vote 5 Dec, 1.15m voters, 1,773 stations, result due Sun night; early count 7.54% reporting Barrow 38.15% / Darboe 26.56% / Bensouda 24.51% (6 Dec 00:37 GMT) | YES | AP/Reuters/Wikipedia/The Standard |
| 37.9% Barrow = NOVEMBER pre-election POLL, not a count | CORRECTED | Strata-AF (dossier mislabelled it "hitung awal") |
| Eisenkot: mandate ends Sun midnight, plans to tell Herzog he has a govt, no 14-day extension; bloc 48/120, needs 61; Netanyahu bloc 53; 67 vs 46 recommendations; UTJ 7, Ra'am 8 | YES | AP/Al Jazeera |
| F1 Abu Dhabi race Sun 17:00 local (13:00 UTC), 58 laps; Hadjar maiden pole 1:23.956 (Sat); Antonelli champion; P3 Russell 282 / Hamilton 275 / Norris 274; Red Bull vs McLaren level | YES | Reuters/AP/Autosport/F1 |
| Chess G10 Sun 15:00 CET (14:00 UTC), Gukesh White must win; Sindarov 5.5–3.5; G9 drawn 41 moves 4 Dec | YES | Chess.com/FIDE |
| Doha Forum day 2, 24th ed., 6,750 delegates, 126 nations | YES (dossier) | Doha Forum/Gulf Times |
| Gaza storm: 20,000+ tents hit since 2 Dec, 1.4m in tents, WHO warning | YES (dossier) | Reuters/WHO |
| Hormuz still shut (IRGC 7 conditions); NO verified "tanker hits mine" | YES | Axios/CENTCOM |
| Hezbollah protests day 5 (from ~2 Dec); Qassem political campaign launched Sat 5 Dec | YES | Reuters |
| F2 Feature Race Sun 09:10 UK, title decider | YES (dossier) | F1/Sky Sports |
| Belgium budget conclave carries into Sunday | YES (moderate) | Reuters via lively-heron #39 |
| KOSPI −5.01% Sat 5 Dec, sharpest drop in months | YES | lively-heron DATE CHECK |
| Modi at 61st police chiefs' meet, Tirupati (Sun) | YES (moderate) | thedailyjagran 6 Dec list |
| Indonesia $194bn pipeline, New Asia Forum Bali; Henna UNESCO (India total 17); KL Rahul ODI vice-captain; India–Angola 7 MoUs; India 52nd governance index | MODERATE — from thedailyjagran dated 6 Dec headline list, not per-item date-verified | thedailyjagran |
| UN chief: Hormuz could reopen if US respects Iran's nuclear rights | MODERATE — SimpleLife 6 Dec top story | SimpleLife |

## Dossier items REJECTED after live re-check (moved to DATE CHECK / dropped)

- Nepal toll 4,027 — announced Thu 3 Dec (AP/Reuters) → DATE CHECK
- MI6 "600,000 Russian troops killed" — speech Sat 5 Dec (CNN) → DATE CHECK
- Rubio spillover warning — NATO Brussels Wed 2 Dec (Reuters); dossier said 5–6 Dec, WRONG → DATE CHECK
- US Democrats shutdown/Iran leverage — AP story 5 Dec 20:00 → DATE CHECK
- Trump renames forest for John Wayne — signed Fri 4 Dec (CNN) → DATE CHECK
- Mauritania boat 100+ feared dead — IOM statement 2 Dec → DATE CHECK
- Venezuela round-5 talks — set for Dec 10 (announced late Nov) → dropped; González return 3 Dec → DATE CHECK
- Germany €7bn space weapons, China satellite interceptor, UK flu record, Mangione 25y, Peru/Ecuador drought — date UNVERIFIED → dropped entirely
- Forbidden claims absent: no "Eisenkot seals deal", no "Barrow wins", no Ebola 6,000, no tanker-mine (Hormuz scene draws buoys, NOT a mine)

## Entry composition (30 stories)

- Panels 1–13: Gambia, Eisenkot, F1 (big 3, WHY only here), Chess, Bitcoin,
  Doha, Gaza, Hormuz, Hezbollah, F2, Belgium, KOSPI, Modi
- ALSO 14–30: F1 parade, BTC weekly loss, Indonesia pipeline, Henna,
  KL Rahul, India–Angola MoUs, India governance index, UN chief Hormuz,
  Gambia/Bensouda, youngest chess match, Doha delegates, F1 P3 fight,
  Sindarov needs 2, Gambia stations, Eisenkot Knesset vote, BTC 5 sessions,
  Hanukkah night 2
- Regions (9, sum 30): AFRICA 4 · MIDDLE EAST 8 · EUROPE 1 · E. ASIA 1 ·
  S.E. ASIA 1 · S. ASIA 3 · SPORTS 8 · N. AMERICA 3 · GLOBAL 1
  (masthead says "9 REGIONS" — NOT "6 continents": verified stories span
  4 continents + sports + global; no verified S. America / Oceania story)
- Stat bar: $43,035 · −24.5% · 5.5–3.5 · 1.15m · 58 · 6,750
- Time strip (UTC): 00:37 Gambia count in · 09:10 F2 title race ·
  11:00 F1 drivers' parade · 13:00 F1 race starts · 14:00 Chess Game 10 ·
  22:00 Eisenkot deadline
- DATE CHECK 14 items (Fort Hood, Reko Diq, Kyiv, BTC <$50k, US jobs,
  Bolton, Fujian fire, Havana leaflet, F-16 Hormuz, Lebanon grenade,
  F1 qualifying, Chess G9, Nvidia 10-Q, Nepal toll)
- Map: rebuilt vs NI1205 blobs — Greenland, UK, Iceland, Japan,
  Indonesia, Madagascar, NZ, ocean labels (ATLANTIC / PACIFIC /
  INDIAN OCEAN), graticule; pins 1–13 spread (Gulf cluster offset)
- New scenes: ballot (Gambia, flag + marble drum), knesset (midnight
  clock), forum (glass towers), hormuz (tanker + closure buoys),
  protest (crowd + placards + yellow flags), parliament (EU flag +
  clock), chart (KOSPI falling bars); reused: f1, f1blue, chess,
  bitcoin, storm, india

## Remaining checks for whoever resumes (N-D6-9)

(a) header/stat/region numbers recomputed from data — asserted in
    render() (regions sum 30, stories 13+17=30); masthead "30 STORIES ·
    9 REGIONS · 13 DRAWN SCENES" + region line printed in ALSO box
(b) no contradictory numbers — BTC $43,035 consistent in masthead
    subhead, panel 5, stat bar; 5.5–3.5 consistent panel 4 + stat bar;
    6,750 consistent panel 6 + stat bar; 1.15m consistent panel 1 +
    stat bar; 58 laps consistent panel 3 + stat bar
(c) scene↔headline 13/13 from crop zoom — NOT YET DONE (needs render)
(d) read at 512×512 + 300px — NOT YET DONE (needs render)
(e) no 6 Dec story with wrong date — done above (see rejected list);
    ALSO 16–21 only moderately verified (flagged in draw.py + here)
(f) WHY only on big-3 — exactly 3 WHY boxes in code (panels 1–3)
(g) no mixed-date slips in one headline — checked in copy above
(h) no forbidden claims — checked (see above)
- Dev score: CANNOT be measured locally (dev grade comes from submit);
  dossier estimate 978–990 (not a promise). Gate (aturan 27) stays
  with DARNO: submit only if dev ≥ live top-50 NI1206 AND > last
  judged submission at submit time. Live board at build start:
  top-1 983.924 (amelia-shofie, per DARNO 07:25 pull); re-pull at
  completion time.
