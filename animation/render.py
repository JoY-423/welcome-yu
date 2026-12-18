import argparse
from pathlib import Path
import shutil
import subprocess

import cv2 as cv
import numpy as np

from geometry import (
    DURATION, FPS, HEIGHT, PORTAL, WIDTH, Stroke, cloud_and_prompt, fraction,
    pen_timeline, smooth,
)


WRITE_END = 4.37
TITLE_FADE = (5.05, 5.63)
LOGO_START, LOGO_END = 5.56, 6.54
PUSH_START = 6.94


def hand_lettering():
    w = Stroke((3, -155)).add(
        (11, -125, 8, -56, 18, -18), (23, 1, 30, 6, 40, -13),
        (52, -39, 60, -76, 71, -97), (75, -106, 80, -105, 82, -94),
        (86, -70, 81, -28, 91, -11), (98, 4, 108, 4, 117, -13),
        (133, -41, 148, -107, 146, -155))
    e_first = Stroke((4, -49)).add(
        (23, -47, 49, -51, 61, -55), (74, -59, 66, -88, 52, -99),
        (28, -117, 5, -90, 3, -52), (0, -20, 15, 0, 38, 0),
        (52, 0, 62, -8, 69, -17))
    l = Stroke((19, -151)).add(
        (22, -164, 19, -170, 16, -152), (10, -123, 4, -64, 4, -35),
        (3, -12, 11, -1, 26, -1), (37, -1, 44, -7, 48, -16))
    c = Stroke((69, -84)).add(
        (61, -102, 48, -111, 34, -107), (13, -103, 2, -82, 2, -55),
        (2, -27, 13, -2, 33, 2), (47, 6, 58, -5, 68, -21))
    o = Stroke((56, -101)).add(
        (43, -109, 28, -107, 15, -93), (1, -79, -4, -54, 1, -32),
        (8, -5, 29, 5, 50, -3), (72, -12, 82, -50, 75, -76),
        (71, -89, 64, -98, 56, -101))
    m_stem = Stroke((11, -105)).add((6, -78, 3, -33, 4, -2))
    m_arch = Stroke((6, -54)).add(
        (11, -79, 27, -106, 45, -102), (58, -99, 62, -79, 61, -58),
        (60, -38, 58, -17, 58, -2))
    m_last = Stroke((61, -59)).add(
        (65, -82, 80, -99, 97, -97), (115, -95, 118, -75, 115, -55),
        (111, -27, 106, 1, 116, 1), (120, 1, 125, -3, 128, -9))
    e_last = Stroke((3, -54)).add(
        (22, -52, 48, -55, 61, -61), (67, -64, 65, -89, 51, -98),
        (30, -111, 5, -91, 3, -56), (0, -27, 12, -3, 34, -1),
        (48, 0, 62, -8, 72, -18))
    y_left = Stroke((3, -155)).add(
        (21, -139, 37, -99, 57, -77), (61, -67, 51, -24, 51, -3))
    y_right = Stroke((122, -155)).add(
        (116, -140, 85, -103, 57, -77))
    u_bowl = Stroke((6, -105)).add(
        (7, -85, 2, -62, 2, -38), (2, -14, 14, 0, 33, 0),
        (48, 0, 63, -18, 69, -34))
    u_stem = Stroke((67, -2)).add((66, -26, 71, -70, 74, -102))

    # The tilt and baseline differ slightly from letter to letter.
    glyphs = [
        (173, .09, -2, [w]), (99, .13, 1, [e_first]), (68, .10, -5, [l]),
        (93, .075, 2, [c]), (99, .10, -1, [o]),
        (150, .09, 2, [m_stem, m_arch, m_last]), (134, .105, -1, [e_last]),
        (147, .095, -3, [y_left, y_right]), (0, .075, 1, [u_bowl, u_stem]),
    ]
    paths, x = [], 0
    for advance, tilt, baseline, strokes in glyphs:
        for stroke in strokes:
            path = stroke.sample()
            path[:, 0] += x - tilt * path[:, 1]
            path[:, 1] = path[:, 1] * 1.10 + 514 + baseline
            paths.append(path)
        x += advance
    edges = np.concatenate(paths)[:, 0]
    offset = np.array([(WIDTH - edges.min() - edges.max()) / 2, 0])
    return [(path + offset, False) for path in paths]


def brush_widths(path):
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True).clip(.001)
    downstroke = np.clip((tangent[:, 1] + .15*tangent[:, 0] + .24) / 1.25, 0, 1)
    along = np.linspace(0, 1, len(path))
    taper = .75 + .25 * np.clip(np.minimum(along, 1-along)/.095, 0, 1)
    widths = np.rint((10.7 + 7.8 * downstroke) * taper).astype(int)
    changes = np.r_[0, np.flatnonzero(np.diff(widths)) + 1, len(path)]
    return [(start, end, int(widths[start])) for start, end in zip(changes[:-1], changes[1:])]


class WelcomeYu:
    def __init__(self):
        letters = hand_lettering()
        self.title = [
            (start, end, path, brush_widths(path) if width else None)
            for start, end, path, width in pen_timeline(letters)
        ]
        u_end = letters[-1][0][-1]
        self.sweep = Stroke(u_end).add(
            (1254, 367, 1300, 346, 1281, 308),
            (1257, 262, 1143, 270, 1043, 300),
            (952, 328, 887, 386, 884, 449),
            (882, 477, 895, 485, 895, 462),
        ).sample()
        self.cloud, *self.prompt = cloud_and_prompt()

        x, y = np.meshgrid(np.arange(WIDTH, dtype=np.float32), np.arange(HEIGHT, dtype=np.float32))
        center_light = np.exp(-((x-720)/780)**2-((y-423)/460)**2)
        blue_light = np.exp(-((x-383)/420)**2-((y-355)/330)**2)
        violet_light = np.exp(-((x-1070)/473)**2-((y-451)/342)**2)
        grain = np.random.default_rng(137).normal(0, .33, x.shape)
        backdrop_rgb = (
            np.array([10, 13, 22])
            + center_light[..., None] * [9, 12, 17]
            + blue_light[..., None] * [2, 5, 13]
            + violet_light[..., None] * [7, 3, 10]
            + grain[..., None]
        )
        self.backdrop = backdrop_rgb[..., ::-1].clip(0, 255).astype(np.float32)
        self.portal_light = (
            np.exp(-((x-PORTAL[0])/231)**2-((y-PORTAL[1])/211)**2)[..., None]
            * np.array([22, 12, 8], dtype=np.float32)
        ).astype(np.float32)

        color_x = x + (y-445) * .19
        stops = [180, 388, 573, 773, 1006, 1235, 1370]
        palette_rgb = np.array([
            (112, 208, 255), (173, 147, 255), (238, 153, 244),
            (255, 146, 143), (255, 201, 116), (106, 236, 190), (101, 210, 255),
        ])
        self.ribbons = np.stack([
            np.interp(color_x, stops, channel) for channel in palette_rgb.T[::-1]
        ], axis=-1).astype(np.float32)
        self.frost = np.array([248, 250, 252], dtype=np.float32)
        self.kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (5, 5))
        self.frame = self.backdrop.copy()

    @staticmethod
    def over(crop, color, weight):
        weight = weight[..., None].astype(np.float32)
        crop += (np.asarray(color, dtype=np.float32) - crop) * weight

    def ribbon(self, points, width, alpha=1, progress=1, tail=None, color=None, brush=None):
        if alpha < .006 or progress <= 0:
            return
        position = progress * (len(points) - 1)
        index = min(int(position), len(points) - 2)
        tip = points[index] + (position - index) * (points[index + 1] - points[index])
        start = max(0, index + 1 - tail) if tail is not None else 0
        part = np.vstack((points[start:index + 1], tip))
        pad = width + 17
        left, top = np.maximum(np.floor(part.min(axis=0)-pad).astype(int), 0)
        right, bottom = np.minimum(np.ceil(part.max(axis=0)+pad).astype(int), [WIDTH, HEIGHT])
        if right <= left or bottom <= top:
            return

        crop = self.frame[top:bottom, left:right]
        tint = self.ribbons[top:bottom, left:right] if color is None else color
        mask = np.zeros(crop.shape[:2], dtype=np.uint8)
        vertices = np.rint((part - [left, top]) * 16).astype(np.int32)
        if brush is None:
            cv.polylines(mask, [vertices], False, 255, width, cv.LINE_AA, shift=4)
        else:
            for start, end, weight in brush:
                if start > index:
                    break
                segment = vertices[max(0, start-1):min(end, index+1)+1]
                cv.polylines(mask, [segment], False, 255, weight, cv.LINE_AA, shift=4)
        halo = cv.GaussianBlur(mask, (0, 0), 4.4)
        self.over(crop, tint, halo * (alpha * .11 / 255))
        self.over(crop, tint, mask * (alpha * .98 / 255))
        if width >= 9:
            # An opaque edge with a softer, broad highlight reads as frosted material.
            inner = cv.GaussianBlur(cv.erode(mask, self.kernel), (0, 0), 1.15)
            self.over(crop, self.frost, inner * (alpha * .30 / 255))

    def tip(self, points, progress, alpha):
        position = progress * (len(points) - 1)
        index = min(int(position), len(points) - 2)
        point = points[index] + (position-index) * (points[index + 1] - points[index])
        self.ribbon(np.array([point, point]), 6, alpha, color=self.frost)

    def lettering(self, now):
        opacity = smooth(fraction(now, .14, .37)) * (1-smooth(fraction(now, *TITLE_FADE)))
        if opacity <= .005:
            return
        write = fraction(now, .17, WRITE_END)
        ink = np.interp(write, [0, .07, .94, 1], [0, .043, .955, 1])
        active = None
        for start, end, path, brush in self.title:
            progress = fraction(ink, start, end)
            if brush is not None:
                self.ribbon(path, 19, opacity, progress, brush=brush)
            if now <= WRITE_END and start <= ink <= end:
                active = (path, progress)
        if active is not None:
            self.tip(*active, .93 * opacity)

    def draw(self, now):
        presence = smooth(fraction(now, 5.29, 6.48)) * (1-smooth(fraction(now, 7.72, 8.37)))
        self.frame = self.backdrop + self.portal_light * np.float32(.61 * presence)
        self.lettering(now)
        movement = fraction(now, WRITE_END, LOGO_START)
        if movement > 0:
            travel = smooth(movement)
            lift = smooth(fraction(travel, .12, .25))
            linger = 1 - smooth(fraction(now, LOGO_START-.05, LOGO_START+.30))
            self.ribbon(self.sweep, 4, .44*lift*linger, travel, tail=101)
            self.ribbon(self.sweep, 6, .73*lift*linger, travel, tail=40)
            if now <= LOGO_START:
                self.tip(self.sweep, travel, .93)

        push = fraction(now, PUSH_START, 8.24)
        scale = np.exp(2.93 * push**1.55)
        angle = .105 * push
        rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        fade = 1 - smooth(fraction(now, 7.88, 8.34))

        def lens(path):
            return (path - PORTAL) @ rotation.T * scale + PORTAL

        rim = lens(self.cloud)
        around = fraction(now, LOGO_START, LOGO_END)
        for depth, strength, color in [
            (.25, .29, (255, 197, 159)),
            (.48, .33, (254, 211, 142)),
            (.73, .40, (253, 190, 194)),
        ]:
            shell = PORTAL + (rim-PORTAL) * depth
            self.ribbon(shell, 5, strength * smooth(4.4*push) * fade, color=color)
        self.ribbon(rim, min(24, round(13*scale**.54)), fade, around, color=(255, 199, 153))
        if 0 < around < 1:
            self.tip(rim, around, .88)

        for path, start, end, width, alpha in zip(
            self.prompt, [LOGO_END, 6.65, 6.78, 6.86],
            [6.65, 6.78, 6.86, PUSH_START], [3, 10, 3, 10], [.64, 1, .64, 1],
        ):
            progress = fraction(now, start, end)
            dissolve = 1-smooth(fraction(now, end, end+.105)) if alpha < 1 else 1
            glyph_fade = 1-smooth(fraction(now, 7.18, 7.61))
            rendered = lens(path)
            self.ribbon(rendered, min(21, round(width*scale**.50)),
                        alpha*dissolve*glyph_fade, progress, color=(246, 248, 244))
            if 0 < progress < 1 and now < PUSH_START:
                self.tip(rendered, progress, .86)
        return self.frame.clip(0, 255).astype(np.uint8)


def find_ffmpeg():
    try:
        from imageio_ffmpeg import get_ffmpeg_exe
    except ImportError:
        return shutil.which("ffmpeg")
    return get_ffmpeg_exe()


def main():
    parser = argparse.ArgumentParser(description="Render the handwritten Welcome Yu intro.")
    parser.add_argument("--output", type=Path, default=Path("build/rendered.mp4"))
    parser.add_argument("--ffmpeg", help="Path to a specific FFmpeg executable")
    parser.add_argument("--encoder", choices=("libx264", "h264_mf"), default="libx264")
    args = parser.parse_args()
    ffmpeg = args.ffmpeg or find_ffmpeg()
    if not ffmpeg:
        parser.error("Install imageio-ffmpeg or supply --ffmpeg PATH.")
    if args.output.suffix.lower() != ".mp4":
        parser.error("Choose an .mp4 output file.")
    if args.output.exists():
        parser.error(f"{args.output} already exists. Choose a new --output path.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    cv.setNumThreads(2)
    art = WelcomeYu()
    quality = ["-b:v", "9500k"] if args.encoder == "h264_mf" else ["-crf", "16"]
    cmd = [
        str(ffmpeg), "-hide_banner", "-loglevel", "error", "-n",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS), "-i", "-", "-an", "-c:v", args.encoder, *quality,
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(args.output),
    ]
    count = round(FPS * DURATION)
    try:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            with encoder.stdin:
                for index in range(count):
                    encoder.stdin.write(art.draw(index / FPS).tobytes())
            if encoder.wait():
                raise SystemExit("FFmpeg encoding failed.")
    except FileNotFoundError:
        parser.error(f"FFmpeg not found at {ffmpeg}")
    except BrokenPipeError:
        raise SystemExit(f"FFmpeg stopped early. Check support for {args.encoder}.") from None
    print(f"{args.output} ({count} frames, {WIDTH}x{HEIGHT}, {FPS} fps)")


if __name__ == "__main__":
    main()
