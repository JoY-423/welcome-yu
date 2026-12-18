import numpy as np


WIDTH, HEIGHT, FPS, DURATION = 1440, 900, 60, 8.35
PORTAL = np.array([1008, 449], dtype=np.float32)


class Stroke:
    def __init__(self, start):
        self.points = [np.array(start, dtype=np.float32)]

    def add(self, *curves):
        for curve in curves:
            start = self.points[-1]
            a, b, end = np.array(curve, dtype=np.float32).reshape(3, 2)
            for t in np.linspace(0, 1, 65)[1:]:
                u = 1 - t
                self.points.append(u**3 * start + 3*u*u*t*a + 3*u*t*t*b + t**3*end)
        return self

    def line(self, x, y):
        p = self.points[-1]
        self.add((*p, x, y, x, y))

    def sample(self):
        points = np.array(self.points)
        lengths = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
        distances = np.linspace(0, lengths[-1], max(2, round(lengths[-1] * 1.25)))
        return np.column_stack([np.interp(distances, lengths, p) for p in points.T]).astype(np.float32)


def pen_timeline(paths):
    steps = []
    for index, (path, joined) in enumerate(paths):
        if index:
            previous, _ = paths[index - 1]
            start, end = previous[-1], path[0]
            outgoing, incoming = start - previous[-2], path[1] - end
            bend = min(15, 0.22 * np.linalg.norm(end - start))
            leave = start + bend * outgoing / np.linalg.norm(outgoing)
            approach = end - bend * incoming / np.linalg.norm(incoming)
            travel = Stroke(start).add((*leave, *approach, *end)).sample()
            steps.append((travel, 5 if joined else 0))
        steps.append((path, 10))
    lengths = [(len(path) - 1) * (1 if width else .86) for path, width in steps]
    times = np.r_[0, np.cumsum(lengths)] / sum(lengths)
    return [(times[i], times[i+1], path, width) for i, (path, width) in enumerate(steps)]


def cloud_and_prompt():
    # The cloud contour is redrawn from the published Codex app mark.
    cloud = Stroke((895, 462)).add(
        (895, 438, 911, 421, 931, 413), (934, 389, 960, 373, 982, 383),
        (998, 360, 1029, 355, 1050, 372), (1064, 382, 1071, 395, 1074, 409),
        (1097, 413, 1116, 434, 1116, 458), (1116, 481, 1102, 501, 1081, 510),
        (1072, 532, 1049, 545, 1025, 539), (1016, 537, 1009, 534, 1003, 529),
        (982, 546, 949, 539, 936, 517), (909, 513, 891, 490, 895, 462))

    into_prompt = Stroke((895, 462)).add((907, 435, 947, 426, 972, 430))
    chevron = Stroke((972, 430))
    chevron.line(999, 452)
    chevron.line(972, 474)
    to_underscore = Stroke((972, 474)).add((979, 487, 1004, 476, 1017, 476))
    underscore = Stroke((1017, 476))
    underscore.line(1047, 476)
    return (cloud.sample(), into_prompt.sample(), chevron.sample(), to_underscore.sample(), underscore.sample())


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def fraction(now, start, end):
    return np.clip((now - start)/(end - start), 0, 1)
