#!/usr/bin/env python3
"""Generate Cloud Kingdoms' mod menu icon: a kingdom in the sky and the
beanstalk up to it.

A squared-off island of the mod's own cloud block floats in open blue sky, its
underside flat the way the kingdoms' are. On it stands a spire's ruined
watchtower in quartz bricks, its top broken away toward the front, a dark
doorway and window in it. Up its left side, out of the bottom of the frame,
climbs the mod's beanstalk, leaves and all, past the edge of the deck.

The scene is drawn three-quarter from above, the way a Minecraft inventory
block is, with a depth buffer. Every face is a texture laid at 1:1 (one
texture pixel to one icon pixel), sheared to the view, never resampled or
smoothed, and lit top, left and right like the game's own block icons. The
beanstalk is built from the mod's own block model, element by element, its
tilted leaves stepped a pixel at a time. A dark rim keeps the white of cloud and
quartz apart from the sky at 32px.

Pure stdlib PNG reader and writer (zlib + struct) so it runs without Pillow,
the same script generated art approach as the rest of the suite.
Deterministic: re-running produces identical bytes.

Usage: python3 generate_icon.py [path/to/minecraft.jar]
"""

import json
import math
import glob
import os
import struct
import sys
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "src/main/resources/assets/cloud-kingdoms-justfatlard/icon.png")

_JAR = None


def minecraft_version():
    """The version this mod targets, so the icon is cut from the same jar the
    mod is built against rather than whatever happens to be cached."""
    path = os.path.join(HERE, "gradle.properties")
    if not os.path.exists(path):
        return None
    for line in open(path):
        key, sep, value = line.partition("=")
        if sep and key.strip() == "minecraft_version":
            return value.strip()
    return None


def find_jar():
    """Loom caches the remapped Minecraft jars after a build; that is where the
    vanilla art comes from. Override with an argument or $MINECRAFT_JAR."""
    global _JAR
    if _JAR:
        return _JAR
    if len(sys.argv) > 1:
        _JAR = sys.argv[1]
        return _JAR
    if os.environ.get("MINECRAFT_JAR"):
        _JAR = os.environ["MINECRAFT_JAR"]
        return _JAR
    cache = os.path.expanduser("~/.gradle/caches/fabric-loom")
    names = ("minecraft-merged.jar", "minecraft-client.jar")
    found = []
    version = minecraft_version()
    if version:
        for name in names:
            found += glob.glob(os.path.join(cache, version, name))
    if not found:
        for name in names:
            found += glob.glob(os.path.join(cache, "*", name))
    if not found:
        sys.exit("no cached Minecraft jar found: build the mod once, "
                 "or pass a jar path as the first argument")
    _JAR = max(found, key=os.path.getmtime)
    return _JAR


def vanilla(name):
    """Read assets/minecraft/textures/<name> out of the vanilla jar."""
    with zipfile.ZipFile(find_jar()) as jar:
        return decode_png(jar.read("assets/minecraft/textures/" + name))


def decode_png(data):
    """Minimal PNG reader: no interlacing, every colour type and bit depth
    vanilla actually ships. Returns rows of RGBA tuples."""
    pos = 8
    idat = b""
    width = height = depth = ctype = None
    palette = trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if tag == b"IHDR":
            width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            assert interlace == 0, "interlaced PNG not supported"
        elif tag == b"PLTE":
            palette = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    stride = (width * channels * depth + 7) // 8
    step = max(1, (channels * depth) // 8)
    raw = zlib.decompress(idat)
    out = bytearray(stride * height)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        filt = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if filt == 1:
            for i in range(step, stride):
                line[i] = (line[i] + line[i - step]) & 0xFF
        elif filt == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif filt == 3:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif filt == 4:
            for i in range(stride):
                a = line[i - step] if i >= step else 0
                b = prev[i]
                c = prev[i - step] if i >= step else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line

    pixels = []
    if depth < 8:
        per = 8 // depth
        mask = (1 << depth) - 1
        for y in range(height):
            base = y * stride
            row = []
            for x in range(width):
                i = x * channels
                value = (out[base + i // per] >> (8 - depth * (i % per + 1))) & mask
                if ctype == 3:
                    r, g, b = palette[value * 3:value * 3 + 3]
                    a = trns[value] if trns and value < len(trns) else 255
                    row.append((r, g, b, a))
                else:
                    v = value * 255 // mask
                    row.append((v, v, v, 255))
            pixels.append(row)
        return pixels

    for y in range(height):
        base = y * stride
        row = []
        for x in range(width):
            i = base + x * channels
            if ctype == 6:
                row.append(tuple(out[i:i + 4]))
            elif ctype == 2:
                row.append((out[i], out[i + 1], out[i + 2], 255))
            elif ctype == 4:
                row.append((out[i], out[i], out[i], out[i + 1]))
            elif ctype == 0:
                row.append((out[i], out[i], out[i], 255))
            else:
                r, g, b = palette[out[i] * 3:out[i] * 3 + 3]
                a = trns[out[i]] if trns and out[i] < len(trns) else 255
                row.append((r, g, b, a))
        pixels.append(row)
    return pixels


def write_png(path, pixels):
    """pixels: rows of RGBA tuples."""
    height = len(pixels)
    width = len(pixels[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in pixels)

    def chunk(tag, body):
        c = tag + body
        return struct.pack(">I", len(body)) + c + struct.pack(">I", zlib.crc32(c))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%dx%d)" % (path, width, height))


def shade(px, factor):
    return (min(255, int(px[0] * factor)), min(255, int(px[1] * factor)),
            min(255, int(px[2] * factor)), px[3])



def tint(px, colour):
    return (px[0] * colour[0] // 255, px[1] * colour[1] // 255,
            px[2] * colour[2] // 255, px[3])


SIZE = 128
TOP, LEFT, RIGHT = 1.0, 0.82, 0.6


class Canvas:
    """A 128px square drawn in the isometric view of a Minecraft inventory
    block: x runs down to the right, z down to the left, y up, one unit to a
    screen pixel. Every face is a texture laid at 1:1, sheared to the view but
    never resampled; a depth buffer sorts what hides what."""

    def __init__(self, ox, oy, ground):
        self.ox, self.oy = ox, oy
        self.px = [[ground(x, y) for x in range(SIZE)] for y in range(SIZE)]
        self.depth = [[None] * SIZE for _ in range(SIZE)]

    def put(self, sx, sy, d, colour):
        if 0 <= sx < SIZE and 0 <= sy < SIZE and colour[3]:
            if self.depth[sy][sx] is None or d >= self.depth[sy][sx]:
                self.depth[sy][sx] = d
                self.px[sy][sx] = colour

    def box(self, x0, y0, z0, w, h, d, left, right=None, top=None, paint=None):
        """A solid box from (x0, y0, z0), w along x, h up, d along z. left is
        the texture of the face toward +z, right toward +x, top the face
        toward +y; each may be a texture or a function (u, v) -> colour, the
        u and v counted in world units from the face's corner."""
        right = right or left
        top = top or left
        x1, y1, z1 = x0 + w, y0 + h, z0 + d
        xs = [x - z for x in (x0, x1) for z in (z0, z1)]
        ys = [(x + z) / 2 - y for x in (x0, x1) for z in (z0, z1) for y in (y0, y1)]
        for sy in range(int(min(ys)) + self.oy - 1, int(max(ys)) + self.oy + 2):
            for sx in range(min(xs) + self.ox - 1, max(xs) + self.ox + 1):
                X = sx - self.ox + 0.5
                Y = sy - self.oy + 0.5
                s = 2 * (Y + y1)
                x, z = (s + X) / 2, (s - X) / 2
                if x0 <= x < x1 and z0 <= z < z1:
                    self.face(sx, sy, x + y1 + z, top, int(x), int(z), TOP)
                    continue
                z = x1 - X
                y = (x1 + z) / 2 - Y
                if z0 <= z < z1 and y0 <= y < y1:
                    self.face(sx, sy, x1 + y + z, right, int(z1 - z), int(y1 - y), RIGHT)
                    continue
                x = X + z1
                y = (x + z1) / 2 - Y
                if x0 <= x < x1 and y0 <= y < y1:
                    self.face(sx, sy, x + y + z1, left, int(x - x0), int(y1 - y), LEFT)

    def face(self, sx, sy, d, tex, u, v, light):
        c = tex(u, v) if callable(tex) else tex[v % len(tex)][u % len(tex[0])]
        if c is not None and c[3]:
            self.put(sx, sy, d, shade(c, light))

    def rimmed(self, rim):
        out = [row[:] for row in self.px]
        for y in range(SIZE):
            for x in range(SIZE):
                if self.depth[y][x] is not None:
                    continue
                if any(0 <= y + dy < SIZE and 0 <= x + dx < SIZE
                       and self.depth[y + dy][x + dx] is not None
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    out[y][x] = rim
        return out


ASSETS = os.path.join(HERE, "src/main/resources/assets/cloud-kingdoms-justfatlard")
SKY = (0x58, 0x8C, 0xE4, 0xFF)
RIM = (0x1E, 0x2A, 0x44, 0xFF)
DARK = (0x2A, 0x2A, 0x36, 0xFF)
CELL = 8            # the island's grid, in icon pixels
DECK = 16           # how thick the island is


def mod_texture(name):
    with open(os.path.join(ASSETS, "textures", name), "rb") as f:
        return decode_png(f.read())


def jitter(i, j):
    """A fixed hash of an island cell in [0, 1)."""
    v = ((i + 3) * 73856093 ^ (j - 3) * 19349663) & 0xFFFF
    return (v * 2654435761 & 0xFFFF) / 65535


def uv_face(tex, uv, w, h, origin=(0, 0)):
    """A face w by h that shows the model's uv rectangle of tex, stretched the
    way the game stretches it. origin is subtracted first, for top faces, whose
    u and v arrive in world units."""
    u0, v0, u1, v1 = uv

    def colour(u, v):
        u -= origin[0]
        v -= origin[1]
        tu = u0 + (u + 0.5) * (u1 - u0) / max(1, w)
        tv = v0 + (v + 0.5) * (v1 - v0) / max(1, h)
        return tex[int(tv) % 16][int(tu) % 16]
    return colour


def element_slices(e):
    """The model's boxes as axis-aligned slices. A leaf is tilted 22.5 degrees
    about its origin; it is cut into one-pixel slices along its length, each
    raised by what the tilt would raise it."""
    lo = [round(c) for c in e["from"]]
    hi = [round(c) for c in e["to"]]
    rot = e.get("rotation")
    if not rot:
        yield lo, hi
        return
    slope = math.tan(math.radians(rot["angle"]))
    o = rot["origin"]
    if rot["axis"] == "z":
        for x in range(lo[0], hi[0]):
            dy = round((x + 0.5 - o[0]) * slope)
            yield [x, lo[1] + dy, lo[2]], [x + 1, hi[1] + dy, hi[2]]
    else:
        for z in range(lo[2], hi[2]):
            dy = round(-(z + 0.5 - o[2]) * slope)
            yield [lo[0], lo[1] + dy, z], [hi[0], hi[1] + dy, z + 1]


def beanstalk_block(c, stalk, model, bx, by, bz):
    """One block of beanstalk, from the mod's model file, at (bx, by, bz)."""
    with open(os.path.join(ASSETS, "models/block/%s.json" % model)) as f:
        elements = json.load(f)["elements"]
    for e in elements:
        faces = e["faces"]
        lo = [round(v) for v in e["from"]]
        hi = [round(v) for v in e["to"]]
        w, h, d = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]
        top = uv_face(stalk, faces["up"]["uv"], w, d, (bx + lo[0], bz + lo[2]))
        south = uv_face(stalk, faces["south"]["uv"], w, h) if "south" in faces else top
        east = uv_face(stalk, faces["east"]["uv"], d, h) if "east" in faces else top
        for a, b in element_slices(e):
            shift = a[0] - lo[0]
            left = (lambda f, s: lambda u, v: f(u + s, v))(south, shift)
            c.box(bx + a[0], by + a[1], bz + a[2], b[0] - a[0], b[1] - a[1], b[2] - a[2],
                  left, east, top)


def island(c, cloud, nx, nz, cut):
    """Cloud cells on a grid, a few corners cut and a few raised a step, flat
    underneath."""
    for i in range(nx):
        for j in range(nz):
            if (i, j) in cut:
                continue
            step = 4 if 1 <= i < nx - 1 and 1 <= j < nz - 1 and jitter(i, j) > 0.6 else 0
            c.box(i * CELL, -DECK, j * CELL, CELL, DECK + step, CELL, cloud)


def ruined_tower(c, quartz, x0, z0, w=24, wall=4):
    """A hollow square tower of wall columns, tall at the back and broken
    away toward the front, a dark doorway and a window in it."""
    n = w // wall
    ring = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, n)]
    ring += [(i, n - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(n - 2, 0, -1)]
    jag = [0, -3, 2, -5, 1, -2, 3, 0, -4, 2, -1, 1, -3, 2, 0, -2, 1, -4, 2, 0]
    for k, (i, j) in enumerate(ring):
        height = int(34 + 10 * math.cos(2 * math.pi * k / len(ring) - 0.8) + jag[k % len(jag)])
        c.box(x0 + i * wall, 0, z0 + j * wall, wall, height, wall, quartz)
    c.box(x0 + wall, 0, z0 + wall, w - 2 * wall, 1, w - 2 * wall, [[DARK]])
    c.box(x0 + 4, 0, z0 + w, 6, 12, 1, [[DARK]])        # doorway, front-left face
    c.box(x0 + w, 14, z0 + 6, 1, 6, 3, [[DARK]])        # window, front-right face


def build_icon():
    cloud = mod_texture("block/cloud.png")
    stalk = mod_texture("block/beanstalk.png")
    quartz = vanilla("block/quartz_bricks.png")

    c = Canvas(76, 44, lambda x, y: SKY)
    island(c, cloud, 7, 5, cut={(0, 0), (6, 4), (0, 4), (6, 0)})
    ruined_tower(c, quartz, 18, 6)
    # five blocks of stalk, the top one standing on the deck's level
    for k in range(5):
        beanstalk_block(c, stalk, ("beanstalk", "beanstalk_b")[k % 2], -10, 16 * (k - 4), 26)
    return c.rimmed(RIM)


if __name__ == "__main__":
    write_png(OUT, build_icon())
