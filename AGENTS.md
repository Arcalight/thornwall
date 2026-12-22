# Thornwall

Single-player card battler for the phone browser. Read `README.md` (scope, stages) and `GLOSSARY.md` (vocabulary) first; decisions are in `docs/adr/`.

## Constraints
- Plain HTML/JS/CSS, no build step (`node` is not installed). Tests run in headless Chrome: `./run-tests.sh`.
- All names, characters, art and sounds must be original. Never copy Clash Royale's.
- `src/battle.js` holds the rules and must not touch the DOM. `src/opponent.js` may only see what `viewFor` gives it, so it cannot cheat.
- Add every new file to `SHELL` in `sw.js`, and raise the number in `CACHE` with every release: phones play from the saved copy and only a new name updates it.
- The site shares its origin with the owner's other GitHub Pages apps: prefix cache names and localStorage keys with `thornwall-`, and never delete others.
- The repo is public and deploys from `main` via GitHub Pages. Commits must use the GitHub noreply address. Never push unasked.
- `gh` is not on PATH; use "/c/Program Files/GitHub CLI/gh.exe" with `-R Arcalight/thornwall`.
