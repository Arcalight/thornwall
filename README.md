# Thornwall

A real-time card battler for your phone's browser: you against the computer. Knights, archers, bears and sparrows fight over two bridges and six towers. Play it at https://arcalight.github.io/thornwall/ (on iPhone: Share, then Add to Home Screen). Works offline after the first visit.

All names, art and sounds are original. Terms: [GLOSSARY.md](GLOSSARY.md). Decisions: [docs/adr/](docs/adr/).

## Stages
The owner tries each stage on their phone before the next one starts.
1. **Playable battle with stand-in art** (done): Practice at three difficulties
2. All 16 Cards with stand-in art, and a Deck picker (done)
3. One trial Blender character, the Bear (done)
4. Final art for all 16 Cards and the Towers, plus music (`music/compose.py` holds the notes, `sounds/make.py` the effects) (done)
5. Trophies, 4 Arenas, instant Chests, gold, Card Levels, unlocks (done)
6. Recorded instruments, weightier effects, and 8 more fantasy and medieval Cards (done)
7. Card Rarity, named rivals, Ranks and mastery (done)
8. **Eight more Cards and two more Arenas** (current). Ideas for later: [docs/next-cards.md](docs/next-cards.md)

## The 32 Cards
- Starting 8: Knight, Archers, Bear, Sparrows, Hedgehogs, Fox, Arrow Rain, Watchtower
- Unlockable 24: Wizard (splash), Boar Rider (charges Towers), Owl Mage (flying, slows), Badger (hits all around it), Catapult (long-range siege), Fireball, Bramble Patch (slows and hurts), Rabbit Burrow (keeps sending out rabbits), Pikemen (long reach, double damage to big Troops), Gnome Sappers (blow up on buildings), Druid (heals friends), Ballista (slow, very hard hits), Troll (heals when left alone), Necromancer (raises skeletons), Wyvern (flying fire breath), War Horn (speeds up friends), Shieldbearers (shots do half damage), Beehive (bees pour out when hit), Gust (blows Troops back), Treant (leaves brambles where it falls), Siege Tower (lands four soldiers at a building), Bard (speeds up Troops near it), Hex Toad (its curse weakens blows), Griffin Rider (flying, dives for a heavy first blow)

## Sound
All music and effects are composed and mixed here. The instruments are recordings from the MuseScore General SoundFont (MIT licence, S. Christian Collins and others; parts by Frank Wen, Michael Cowgill, and CC0 samples by Versilian Studios), played by FluidSynth when the files are made.

## Progression
The numbers are in `src/progress.js`.
- A win gives 30 Trophies and a Chest that opens at once: gold, copies of Cards, and a new Card while the Arena still has one to unlock
- A loss costs 10 Trophies (up to 20 in the last Arena) but gives a little gold, more in later Arenas, and never drops the Player out of an Arena
- The Opponent's skill, Card Levels and Cards follow the Player's Trophies. Its Cards are never far above the Player's own Levels, and it eases off after losses in a row. It never cheats
- Each Card Level adds 7% health and damage, up to Level 8. Towers are as strong as the average Card in their Deck
- Every rival has a name, favourite Cards and a habit (`RIVALS`). Whoever beats the Player offers a rematch
- After the last Arena every 100 Trophies bring a new Rank and a grand Chest
- Winning 10, 30 and 75 Battles with a Card in the Deck earns mastery stars and gold
- Cards are Common, Rare, Heroic or Fabled (`TW.rarities` in `src/cards.js`). Chests pick rarer Cards less often, and those need fewer copies, so none is stronger or much slower to raise
- Practice has every Card open at Level 1, with its own Deck, and earns nothing
- Progress is saved on each phone (`thornwall-progress`); no accounts

## Develop
Plain HTML/JS/CSS, no build step. Serve the folder with `python -m http.server 8123`. Run the tests with `./run-tests.sh` (headless Chrome).

Characters are modelled in Python with Blender: `art/kit.py` holds the shared look, `art/rig.py` the skeleton and moves of two-legged ones, one file per character its model, and `art/render.py` renders the sheets in `sprites/` (`art/things.py` holds the Chest, coin and Trophy; `pip install bpy pillow`, then `python art/render.py bear`).
