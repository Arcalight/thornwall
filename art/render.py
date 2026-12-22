"""Renders a character to the game: a sprite sheet per team, a Card portrait and the numbers the game needs.

    pip install bpy pillow        (Blender as a Python module; tested with 5.3)
    python art/render.py bear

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
from PIL import Image, ImageChops, ImageFilter
import kit

OUT, DATA = os.path.join(HERE, '..', 'sprites'), os.path.join(HERE, '..', 'src', 'sprite-data.js')
TEAMS = {'blue': {'main': '#2f7bff', 'dark': '#1f56c4', 'light': '#a9d0ff'}, 'red': {'main': '#ee2f3a', 'dark': '#a81f35', 'light': '#ffc2ba'}}
TILE, SPAN, LIFT, ELEVATION = 56, 3.6, 1.05, 38  # pixels per tile, tiles across a frame, what the camera looks at
TURNS = (0, 45, 90, 135, 180)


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


def main(name):
    model = importlib.import_module(name)
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(tempfile.mkdtemp(), 'f.png')
    size = round(TILE * SPAN)
    frames = {}
    for team, colors in TEAMS.items():
        scene = kit.stage(size, SPAN, LIFT, ELEVATION)
        joints = model.build(colors)
        frames[team] = []
        for turn in TURNS:
            row = []
            for action, count in (('walk', model.WALK), ('strike', model.STRIKE)):
                for i in range(count):
                    model.pose(joints, action, i)
                    joints['root'].rotation_euler.z = math.radians(turn)
                    row.append(outline(shot(scene, tmp), 1.2))
            frames[team].append(row)
        if team == 'blue':
            scene.render.resolution_x = scene.render.resolution_y = 420
            scene.camera.data.ortho_scale = 2.75
            model.pose(joints, *model.PORTRAIT[:2])
            joints['root'].rotation_euler.z = math.radians(model.PORTRAIT[2])
            card = outline(shot(scene, tmp), 3)
            card.crop(card.getbbox()).save(os.path.join(OUT, name + '-card.webp'), quality=88, method=6)
    # trim every frame to the same box
    box = None
    for rows in frames.values():
        for row in rows:
            for im in row:
                b = im.getbbox()
                box = b if not box else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    w, h = box[2] - box[0], box[3] - box[1]
    for team, rows in frames.items():
        sheet = Image.new('RGBA', (w * len(rows[0]), h * len(rows)))
        for y, row in enumerate(rows):
            for x, im in enumerate(row):
                sheet.paste(im.crop(box), (x * w, y * h))
        sheet.save(os.path.join(OUT, f'{name}-{team}.webp'), quality=78, alpha_quality=60, method=6)
    foot = size / 2 + LIFT * math.cos(math.radians(ELEVATION)) * TILE
    data = {}
    if os.path.exists(DATA):
        data = json.loads(re.search(r'spriteData = (\{.*\});', open(DATA).read(), re.S).group(1))
    data[name] = {'w': w, 'h': h, 'footX': round(size / 2 - box[0], 1), 'footY': round(foot - box[1], 1), 'tile': TILE, 'walk': model.WALK, 'strike': model.STRIKE, 'stride': model.STRIDE}
    with open(DATA, 'w', newline='\n') as f:
        f.write('/* Written by art/render.py. Do not edit by hand. */\n(window.Thornwall = window.Thornwall || {}).spriteData = ' + json.dumps(data, indent=2) + ';\n')
    print('frame', w, h, 'saved', name)


main(sys.argv[1])
