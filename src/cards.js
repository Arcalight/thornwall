/* The Card Pool. Distances are in tiles, times in seconds. `range` is the gap between edges. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const troop = (o) => Object.assign({ type: 'troop', count: 1, sight: 5.5, air: false, hitsAir: false, buildingsOnly: false }, o);

  TW.cards = {
    knight: troop({ name: 'Knight', cost: 3, hp: 690, dmg: 79, hitTime: 1.1, range: 0.4, speed: 1, r: 0.5, mass: 6, blurb: 'Sturdy fighter' }),
    archers: troop({ name: 'Archers', cost: 3, count: 2, hp: 125, dmg: 43, hitTime: 1, range: 4.6, speed: 1, r: 0.4, mass: 3, hitsAir: true, shot: 'arrow', blurb: 'Ranged pair' }),
    bear: troop({ name: 'Bear', cost: 5, hp: 1800, dmg: 126, hitTime: 1.5, range: 0.4, speed: 0.75, r: 0.8, mass: 18, sight: 7, buildingsOnly: true, blurb: 'Only attacks buildings' }),
    sparrows: troop({ name: 'Sparrows', cost: 2, count: 5, hp: 32, dmg: 32, hitTime: 1.3, range: 0.6, speed: 1.6, r: 0.32, mass: 2, air: true, hitsAir: true, blurb: 'Flying swarm' }),
    hedgehogs: troop({ name: 'Hedgehogs', cost: 2, count: 3, hp: 80, dmg: 47, hitTime: 1.1, range: 0.4, speed: 1.8, r: 0.36, mass: 2, blurb: 'Quick ground swarm' }),
    fox: troop({ name: 'Fox', cost: 4, hp: 520, dmg: 270, hitTime: 1.6, range: 0.5, speed: 1.5, r: 0.45, mass: 4, blurb: 'Fast, fragile duelist' }),
    arrowrain: { type: 'spell', name: 'Arrow Rain', cost: 3, dmg: 115, towerDmg: 40, radius: 3.5, delay: 1, blurb: 'Hits a wide area' },
    watchtower: { type: 'building', name: 'Watchtower', cost: 4, count: 1, hp: 800, dmg: 52, hitTime: 0.9, range: 4.8, sight: 4.8, speed: 0, r: 0.9, mass: 1e9, air: false, hitsAir: true, shot: 'arrow', life: 30, blurb: 'Defensive building' },

    wizard: troop({ name: 'Wizard', cost: 5, hp: 340, dmg: 120, hitTime: 1.6, range: 4.6, speed: 1, r: 0.45, mass: 4, hitsAir: true, shot: 'spark', splash: 1.3, blurb: 'Blasts groups from range' }),
    boar: troop({ name: 'Boar Rider', cost: 4, hp: 780, dmg: 125, hitTime: 1.6, range: 0.4, speed: 1.3, r: 0.6, mass: 8, sight: 7, buildingsOnly: true, charge: 2.5, blurb: 'Charges Towers for a double hit' }),
    owl: troop({ name: 'Owl Mage', cost: 4, hp: 400, dmg: 48, hitTime: 1.6, range: 4, speed: 1, r: 0.45, mass: 4, air: true, hitsAir: true, shot: 'frost', splash: 0.9, slow: 2, blurb: 'Flies and slows enemies' }),
    badger: troop({ name: 'Badger', cost: 4, hp: 900, dmg: 105, hitTime: 1.5, range: 0.5, speed: 1, r: 0.55, mass: 7, around: 1.2, blurb: 'Hits everything around it' }),
    catapult: troop({ name: 'Catapult', cost: 5, hp: 520, dmg: 185, hitTime: 2.6, range: 6.4, speed: 0.7, r: 0.7, mass: 10, sight: 7, buildingsOnly: true, shot: 'rock', splash: 1.2, blurb: 'Outranges Towers, helpless up close' }),
    fireball: { type: 'spell', name: 'Fireball', cost: 4, dmg: 330, towerDmg: 115, radius: 2.3, delay: 1.2, blurb: 'Heavy damage in a small area' },
    bramble: { type: 'spell', name: 'Bramble Patch', cost: 3, dmg: 14, towerDmg: 4, radius: 2.8, delay: 0.6, lasts: 5, every: 0.5, groundOnly: true, blurb: 'Slows and hurts ground Troops' },
    burrow: { type: 'building', name: 'Rabbit Burrow', cost: 4, count: 1, hp: 650, dmg: 0, hitTime: 1, range: 0, sight: 0, speed: 0, r: 0.9, mass: 1e9, air: false, life: 36, spawn: { card: 'rabbit', count: 2, every: 4.2 }, blurb: 'Keeps sending out rabbits' },

    pikemen: troop({ name: 'Pikemen', cost: 4, count: 2, hp: 430, dmg: 72, hitTime: 1.3, range: 1.4, speed: 1, r: 0.42, mass: 5, big: 2, blurb: 'Long reach, double damage to big Troops' }),
    sapper: troop({ name: 'Gnome Sappers', cost: 3, count: 2, hp: 220, dmg: 230, hitTime: 1, range: 0.3, speed: 1.7, r: 0.36, mass: 2, sight: 7, buildingsOnly: true, keg: 1.4, blurb: 'Run at buildings and blow up' }),
    druid: troop({ name: 'Druid', cost: 4, hp: 480, dmg: 56, hitTime: 1.2, range: 4.2, speed: 1, r: 0.45, mass: 4, hitsAir: true, shot: 'seed', heal: { hp: 42, reach: 3.2, every: 1 }, blurb: 'Heals Troops nearby' }),
    ballista: { type: 'building', name: 'Ballista', cost: 5, count: 1, hp: 800, dmg: 215, hitTime: 2.4, range: 6.5, sight: 6.5, speed: 0, r: 0.9, mass: 1e9, air: false, hitsAir: true, shot: 'spear', life: 30, blurb: 'Slow, but hits very hard' },
    troll: troop({ name: 'Troll', cost: 6, hp: 1650, dmg: 165, hitTime: 1.8, range: 0.5, speed: 0.75, r: 0.8, mass: 18, regen: 70, blurb: 'Heals itself when left alone' }),
    necromancer: troop({ name: 'Necromancer', cost: 5, hp: 440, dmg: 72, hitTime: 1.5, range: 4.6, speed: 0.9, r: 0.45, mass: 4, hitsAir: true, shot: 'soul', spawn: { card: 'skeleton', count: 2, every: 5.5 }, blurb: 'Raises skeletons as it goes' }),
    wyvern: troop({ name: 'Wyvern', cost: 5, hp: 680, dmg: 88, hitTime: 1.6, range: 2.6, speed: 1.1, r: 0.6, mass: 7, air: true, hitsAir: true, shot: 'flame', splash: 1.1, blurb: 'Flies and breathes fire on groups' }),
    warhorn: { type: 'spell', name: 'War Horn', cost: 3, radius: 3.8, delay: 0.5, haste: 8.5, blurb: 'Your Troops move and strike faster' },

    shields: troop({ name: 'Shieldbearers', cost: 4, count: 3, hp: 330, dmg: 48, hitTime: 1.3, range: 0.4, speed: 0.8, r: 0.44, mass: 6, guard: 0.5, blurb: 'Shots do them half damage' }),
    beehive: { type: 'building', name: 'Beehive', cost: 3, count: 1, hp: 520, dmg: 0, hitTime: 1, range: 0, sight: 0, speed: 0, r: 0.8, mass: 1e9, air: false, life: 30, swarm: { card: 'bee', count: 3, every: 2.6 }, blurb: 'Bees pour out when it is hit' },
    gust: { type: 'spell', name: 'Gust', cost: 2, dmg: 30, towerDmg: 10, radius: 3.2, delay: 0.4, push: 4, blurb: 'Blows enemy Troops back' },
    treant: troop({ name: 'Treant', cost: 5, hp: 1500, dmg: 110, hitTime: 1.7, range: 0.5, speed: 0.7, r: 0.75, mass: 14, leaves: { card: 'bramble', radius: 2.2, lasts: 4 }, blurb: 'Leaves brambles where it falls' }),
    siegetower: troop({ name: 'Siege Tower', cost: 6, hp: 1500, dmg: 0, hitTime: 1, range: 0.5, speed: 0.65, r: 0.8, mass: 20, sight: 7, buildingsOnly: true, unload: { card: 'soldier', count: 4, early: 2, stands: 8 }, blurb: 'Lands four soldiers at a building' }),
    bard: troop({ name: 'Bard', cost: 3, hp: 370, dmg: 40, hitTime: 1.2, range: 3.5, speed: 1, r: 0.42, mass: 3, hitsAir: true, shot: 'note', song: 3, blurb: 'Troops nearby move and strike faster' }),
    hextoad: troop({ name: 'Hex Toad', cost: 4, hp: 480, dmg: 60, hitTime: 1.6, range: 4.5, speed: 0.95, r: 0.5, mass: 5, hitsAir: true, shot: 'hex', splash: 1, weaken: 3, blurb: 'Its curse weakens enemy blows' }),
    griffin: troop({ name: 'Griffin Rider', cost: 6, hp: 950, dmg: 130, hitTime: 1.5, range: 0.8, speed: 1.3, r: 0.65, mass: 8, air: true, hitsAir: true, dive: { after: 3, from: 4, power: 2.2 }, blurb: 'Dives for a heavy first blow' }),
  };
  TW.pool = Object.keys(TW.cards);
  // Not Cards: they only come out of another Card, such as a Burrow or a Siege Tower. Their cost is what one is worth to the Opponent's planning.
  TW.cards.rabbit = troop({ name: 'Rabbit', cost: 0.6, hp: 70, dmg: 42, hitTime: 1.1, range: 0.4, speed: 1.5, r: 0.33, mass: 2 });
  TW.cards.skeleton = troop({ name: 'Skeleton', cost: 0.6, hp: 60, dmg: 45, hitTime: 1.1, range: 0.4, speed: 1.3, r: 0.33, mass: 2 });
  TW.cards.bee = troop({ name: 'Bee', cost: 0.4, hp: 24, dmg: 26, hitTime: 1, range: 0.4, speed: 1.8, r: 0.26, mass: 1, air: true, hitsAir: true });
  TW.cards.soldier = troop({ name: 'Soldier', cost: 1, hp: 230, dmg: 60, hitTime: 1.2, range: 0.4, speed: 1.1, r: 0.4, mass: 4 });
  for (const id in TW.cards) TW.cards[id].id = id;

  /* Rarity says how seldom copies turn up. A rarer Card is not stronger. `odds`: how often a Chest picks it, `copies`: what share
     of the copies it needs. A Chest gives copies / odds of the usual number, so every Card rises about equally fast. */
  TW.rarities = [
    { id: 'common', name: 'Common', color: '#aab3c8', odds: 1, copies: 1, cards: ['knight', 'archers', 'sparrows', 'hedgehogs', 'arrowrain', 'watchtower', 'pikemen', 'bramble', 'shields', 'beehive', 'gust'] },
    { id: 'rare', name: 'Rare', color: '#2fd0a6', odds: 0.7, copies: 0.5, cards: ['bear', 'fox', 'boar', 'badger', 'burrow', 'sapper', 'fireball', 'ballista', 'treant', 'siegetower'] },
    { id: 'heroic', name: 'Heroic', color: '#b96bff', odds: 0.45, copies: 0.3, cards: ['wizard', 'owl', 'druid', 'catapult', 'warhorn', 'bard', 'hextoad'] },
    { id: 'fabled', name: 'Fabled', color: '#ffc02e', odds: 0.3, copies: 0.2, cards: ['troll', 'necromancer', 'wyvern', 'griffin'] },
  ];
  TW.rarities.forEach((r, rank) => { r.rank = rank; for (const id of r.cards) TW.cards[id].rarity = r; });

  TW.starterDeck = ['knight', 'archers', 'bear', 'sparrows', 'hedgehogs', 'fox', 'arrowrain', 'watchtower'];
})();
