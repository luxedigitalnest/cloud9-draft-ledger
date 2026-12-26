# Draft Ledger

Independent coaching prototype by Luxe DigitalNest. Compare an illustrative 15-champion League of Legends pool across a fearless-style draft series. Ratings are hand-authored synthetic examples, not Riot or GRID match data. No live integrations, prediction or affiliation.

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

Original software code: copyright 2026 Luxe DigitalNest, MIT license. League of Legends, its champion names and associated trademarks remain their respective owners' property. References are nominative only; no logo, official images, external assets or third-party game dataset is bundled. Not endorsed by or affiliated with Riot Games, GRID or Cloud9. No paid or live service is used.

Release candidate only. No public deployment or hackathon submission is represented here.
