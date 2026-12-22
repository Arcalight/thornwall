"""Renders a character to the game: a sprite sheet per team, a Card portrait and the numbers the game needs.

    pip install bpy pillow        (Blender as a Python module; tested with 5.3)
    python art/render.py              (everything: about half an hour)
    python art/render.py bear owl     (only these)

A sheet has one row per direction (facing the camera, then turning to its left up to fully away) and one column per
frame: the walk, then the strike. The game mirrors the rows for the other three directions.
"""
import importlib
import json
import math
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from PIL import Image, ImageFilter
import kit
import spells
import things

OUT, DATA = os.path.join(HERE, '..', 'sprites'), os.path.join(HERE, '..', 'src', 'sprite-data.js')
TEAMS = {'blue': {'main': '#2f7bff', 'dark': '#1f56c4', 'light': '#a9d0ff'}, 'red': {'main': '#ee2f3a', 'dark': '#a81f35', 'light': '#ffc2ba'}}
TILE, ELEVATION = 56, 38  # pixels per tile
# A character module may set SCALE (its size in the game), TURNS, LOOP (cycles a second of a walk that never stops)
# and CARD (False: no portrait). One with a 'turn' joint turns only that part.
TURNS = (0, 45, 90, 135, 180)
CAST = ['bear', 'knight', 'archers', 'sparrows', 'hedgehogs', 'fox', 'watchtower', 'wizard', 'boar', 'owl', 'badger', 'catapult', 'burrow', 'rabbit', 'pikemen', 'sapper', 'druid', 'ballista', 'troll', 'necromancer', 'skeleton', 'wyvern', 'shields', 'beehive', 'bee', 'treant', 'siegetower', 'soldier', 'bard', 'hextoad', 'griffin', 'sidetower', 'kingtower']

def shot(scene, path):
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return Image.open(path).convert('RGBA').copy()


def outline(im, width):
    """A soft dark edge, so the character stands clear of the grass and matches the rest of the art."""
    edge = im.getchannel('A').filter(ImageFilter.MaxFilter(2 * math.ceil(width) + 1)).filter(ImageFilter.GaussianBlur(width * 0.45))
    back = Image.new('RGBA', im.size, '#2a1a33')
    back.putalpha(edge.point(lambda v: int(v * 0.85)))
    back.alpha_composite(im)
    return back


def picture(name, draw):
    scene = kit.stage(420, 2.9, 0.95, ELEVATION)
    draw()
    card = outline(shot(scene, os.path.join(tempfile.mkdtemp(), 'f.png')), 3)
    card.crop(card.getbbox()).save(os.path.join(OUT, name + ('-card.webp' if name in spells.PICTURES else '.webp')), quality=84, method=6)


def character(name):
    """Renders one character and returns the numbers the game needs to draw it."""
    model = importlib.import_module(name)
    tmp = os.path.join(tempfile.mkdtemp(), 'f.png')
    scale, turns = TILE * getattr(model, 'SCALE', 1), getattr(model, 'TURNS', TURNS)
    size = round(scale * model.SPAN)
    frames = {}
    for team, colors in TEAMS.items():
        scene = kit.stage(size, model.SPAN, model.LIFT, ELEVATION)
        joints = model.build(colors)
        facing = joints.get('turn') or joints['root']
        frames[team] = []
        for turn in turns:
            row = []
            for action, count in (('walk', model.WALK), ('strike', model.STRIKE)):
                for i in range(count):
                    model.pose(joints, action, i)
                    facing.rotation_euler.z = math.radians(turn)
                    row.append(outline(shot(scene, tmp), 1.2))
            frames[team].append(row)
        if team == 'blue' and getattr(model, 'CARD', True):
            action, i, turn = model.PORTRAIT
            scene.render.resolution_x = scene.render.resolution_y = 560
            model.pose(joints, action, i)
            facing.rotation_euler.z = math.radians(turn)
            card = outline(shot(scene, tmp), 3)
            card.crop(card.getbbox()).save(os.path.join(OUT, name + '-card.webp'), quality=84, method=6)
    # trim every frame to the same box
    boxes = [im.getbbox() for rows in frames.values() for row in rows for im in row]
    box = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    w, h = box[2] - box[0], box[3] - box[1]
    for team, rows in frames.items():
        sheet = Image.new('RGBA', (w * len(rows[0]), h * len(rows)))
        for y, row in enumerate(rows):
            for x, im in enumerate(row):
                sheet.paste(im.crop(box), (x * w, y * h))
        sheet.save(os.path.join(OUT, f'{name}-{team}.webp'), quality=78, alpha_quality=60, method=6)
    foot = size / 2 + model.LIFT * math.cos(math.radians(ELEVATION)) * scale
    data = {'w': w, 'h': h, 'footX': round(size / 2 - box[0], 1), 'footY': round(foot - box[1], 1), 'tile': TILE,
            'rows': len(turns), 'walk': model.WALK, 'strike': model.STRIKE, 'stride': model.STRIDE}
    if hasattr(model, 'LOOP'):
        data['loop'] = model.LOOP
    print('rendered', name, w, h, flush=True)
    return name, data


def main(names):
    pictures = {**spells.PICTURES, **things.PICTURES}
    os.makedirs(OUT, exist_ok=True)
    for name in names or pictures:
        if name in pictures:
            picture(name, pictures[name])
    for name in [n for n in names or CAST if n not in pictures]:
        numbers, data = character(name)[1], {}
        if os.path.exists(DATA): # read afresh each time, so several of these can run side by side
            data = json.loads(re.search(r'spriteData = (\{.*\});', open(DATA).read(), re.S).group(1))
        data[name] = numbers
        with open(DATA, 'w', newline='\n') as f:
            rows = ',\n'.join('  ' + json.dumps(k) + ': ' + json.dumps(data[k]) for k in CAST if k in data)
            f.write('/* Written by art/render.py. Do not edit by hand. */\n(window.Thornwall = window.Thornwall || {}).spriteData = {\n' + rows + '\n};\n')


main(sys.argv[1:])
