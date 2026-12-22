/* The Card Pool. Distances are in tiles, times in seconds. `range` is the gap between edges. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const troop = (o) => Object.assign({ type: 'troop', count: 1, sight: 5.5, air: false, hitsAir: false, buildingsOnly: false }, o);

  TW.cards = {
    knight: troop({ name: 'Knight', cost: 3, hp: 690, dmg: 79, hitTime: 1.2, range: 0.4, speed: 1, r: 0.5, mass: 6, blurb: 'Sturdy fighter' }),
    archers: troop({ name: 'Archers', cost: 3, count: 2, hp: 125, dmg: 43, hitTime: 1, range: 4.6, speed: 1, r: 0.4, mass: 3, hitsAir: true, shot: 'arrow', blurb: 'Ranged pair' }),
    bear: troop({ name: 'Bear', cost: 5, hp: 1900, dmg: 126, hitTime: 1.5, range: 0.4, speed: 0.75, r: 0.8, mass: 18, sight: 7, buildingsOnly: true, blurb: 'Only attacks buildings' }),
    sparrows: troop({ name: 'Sparrows', cost: 2, count: 5, hp: 32, dmg: 32, hitTime: 1.3, range: 0.6, speed: 1.6, r: 0.32, mass: 2, air: true, hitsAir: true, blurb: 'Flying swarm' }),
    hedgehogs: troop({ name: 'Hedgehogs', cost: 2, count: 3, hp: 80, dmg: 47, hitTime: 1.1, range: 0.4, speed: 1.8, r: 0.36, mass: 2, blurb: 'Quick ground swarm' }),
    fox: troop({ name: 'Fox', cost: 4, hp: 520, dmg: 270, hitTime: 1.6, range: 0.5, speed: 1.5, r: 0.45, mass: 4, blurb: 'Fast, fragile duelist' }),
    arrowrain: { type: 'spell', name: 'Arrow Rain', cost: 3, dmg: 115, towerDmg: 40, radius: 3.5, delay: 1, blurb: 'Hits a wide area' },
    watchtower: { type: 'building', name: 'Watchtower', cost: 4, count: 1, hp: 700, dmg: 50, hitTime: 0.9, range: 4.8, sight: 4.8, speed: 0, r: 0.9, mass: 1e9, air: false, hitsAir: true, shot: 'arrow', life: 30, blurb: 'Defensive building' },
  };
  for (const id in TW.cards) TW.cards[id].id = id;

  TW.starterDeck = ['knight', 'archers', 'bear', 'sparrows', 'hedgehogs', 'fox', 'arrowrain', 'watchtower'];
})();
