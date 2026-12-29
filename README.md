# Draft Ledger

Independent coaching prototype by Luxe DigitalNest. Compare an illustrative 15-option original roster for League of Legends-style draft planning across a fearless-style draft series. Ratings are hand-authored synthetic examples, not Riot or GRID match data. No live integrations, prediction or affiliation.

## Try it

Open `index.html` in a browser. All analysis runs locally, without API requests, credentials, downloads or persistence. The same file can be served at a nested static URL (such as GitHub Pages) without a backend. The old optional Python service is preserved: `python app.py` opens at http://127.0.0.1:18766 (loopback only); its JSON API remains available for local verification.

1. Select champions to exclude because they were used in earlier games, are current picks, or are banned. Use Ctrl/Cmd-click for several choices.
2. Select a lane; set pressure, teamfight and flexibility weights (0-100 with a positive total).
3. Analyze. Candidates are scored by normalized weighted sum; highest first, ties by name. Conflicting picks and invalid inputs are rejected.

The prototype represents prior-game exclusions as one input list. It does not encode every tournament format, side, patch or match rule. Scores are advisory examples, not actual win probabilities.

## Reproduce tests

`python -m unittest test_engine -v` (Python standard library).

Browser parity and interaction checks: install Playwright separately if unavailable, then run `python -m unittest -v` on a Windows machine with Google Chrome at the usual installation path (the tests use a fresh, headless browser profile and a temporary loopback static server; no account or wallet). No browser installation is required to use the static demo.

## Rights & status

Original software code: copyright 2026 Luxe DigitalNest, MIT license. The sample labels are original role-based placeholders, with no official game assets, champion artwork, logos, or third-party match data. League of Legends and Riot Games are referenced only to identify the intended coaching context. Draft Ledger is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and associated properties are trademarks of their respective owner. Not endorsed by or affiliated with Riot Games, GRID or Cloud9. No paid or live service is used.

Release candidate only. No public deployment or hackathon submission is represented here.

## Series evidence (development candidate)

Select optional initial-game picks, choose current picks and bans, then use **Complete game & advance**. The ledger records each completed game, refreshes the current game number, and explains each unavailable champion by prior game, current pick, or current ban. Current bans reset on advancement; prior picks cannot repeat. **Reset series** clears this local session. No data leaves the page. These rules model an illustrative series, not the full tournament rulebook.

Run `python -m unittest test_engine test_series -v` to test scoring, game transitions, invalid inputs, exclusion reasons and JavaScript/Python parity (Node.js required for parity). Browser UI verification is separate.

## Draft snapshot and validation

The **Download draft snapshot** button exports the current analysis as JSON with explicit `synthetic` data labeling, completed games, current picks and bans, lane, weights, candidate scores and exclusion reasons. No data leaves the browser. The snapshot is recomputed from the current input and invalid drafts cannot export or advance the series. Use this evidence to review coaching assumptions, not as an official match record or win prediction.

### Development and verification

A series-development candidate was first tested against its 15 existing tests. Further Chrome QA caught a state mutation when weights were invalid. A regression test reproduced the bug, then passed after validation-before-advance was implemented. The snapshot handler and UI control were implemented in the installed PyCharm 2026.3.2 editor on Dec 29, 2026. The IDE terminal ran all 18 tests successfully, including fresh export parity and invalid export prevention. The independent Python/JavaScript run also matched all 500 seeded decimal-weight combinations across the five roles. No live match data, affiliation, third-party images, paid subscription, or production API is claimed.
