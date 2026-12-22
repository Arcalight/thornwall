# Thornwall

A real-time card battler for your phone's browser: you against the computer. Knights, archers, bears and sparrows fight over two bridges and six towers. Play it at https://arcalight.github.io/thornwall/ (on iPhone: Share, then Add to Home Screen). Works offline after the first visit.

All names, art and sounds are original. Terms: [GLOSSARY.md](GLOSSARY.md). Decisions: [docs/adr/](docs/adr/).

## Stages
The owner tries each stage on their phone before the next one starts.
1. **Playable battle with stand-in art** (done): Practice at three difficulties
2. All 16 Cards with stand-in art, and a Deck picker (done)
3. One trial Blender character, the Bear (done)
4. **Final art for all 16 Cards and the Towers** (current), plus music (`music/compose.py` holds the notes and renders the loops)
5. Trophies, 4 Arenas, instant Chests, gold, Card Levels, unlocks

## The 16 Cards
- Starting 8: Knight, Archers, Bear, Sparrows, Hedgehogs, Fox, Arrow Rain, Watchtower
- Unlockable 8: Wizard (splash), Boar Rider (charges Towers), Owl Mage (flying, slows), Badger (hits all around it), Catapult (long-range siege), Fireball, Bramble Patch (slows and hurts), Rabbit Burrow (keeps sending out rabbits)

Until stage 5 adds unlocks, all 16 can be put in the Deck. The Opponent brings a random fair Deck each Battle.

## Agreed for stage 5
- Difficulty and the Opponent's Card Levels follow the Player's Trophies; the Opponent never cheats
- A win gives a Chest that opens at once. A loss costs a few Trophies and gives a little gold, and never drops the Player out of an Arena
- Progress is saved on each phone; no accounts

## Develop
Plain HTML/JS/CSS, no build step. Serve the folder with `python -m http.server 8123`. Run the tests with `./run-tests.sh` (headless Chrome).

Characters are modelled in Python with Blender: `art/kit.py` holds the shared look, `art/rig.py` the skeleton and moves of two-legged ones, one file per character its model, and `art/render.py` renders the sheets in `sprites/` (`pip install bpy pillow`, then `python art/render.py bear`).
