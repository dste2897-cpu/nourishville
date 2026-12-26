# NourishVille

A meal and workout log that plays like a small 3D town game.

- `app/`: the game. `python3 app/make_preview.py` builds it. `app/nourish.py` is the server that puts it online, and `app/live.js` joins the two
- Tests: `cd agents && python -m pytest`, `node app/tests/play.js`, and `node app/tests/live.js` (two people at once)
- `agents/`: sign-in, alerts, private storage and backups, which NourishVille uses, plus the first version's payments and AI helpers, which it doesn't use yet
- `render.yaml` and `RENDER.md`: how to put it online with Render
- `START-HERE.md`: what the app does and how to use it
- `stock-version/` and `town/`: earlier versions, kept for reference

Never put keys or passwords in this repository. They belong in Render's Environment page.

All rights reserved. The code is public to read, not free to reuse.
