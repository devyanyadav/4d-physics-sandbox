"""Motion trails and w colouring: both are display layers, nothing here touches physics state.
main.py appends positions after each physics step."""
import colorsys
from collections import deque

import numpy as np

from functions import change_view_position, change_view_orientation

TRAIL_LENGTH = 150      # points kept per object (one per physics step)
MIN_BRIGHTNESS = 0.4    # brightness of the oldest point; the newest is 1.0
DARKER = 0.65           # colour multiplier for positive charge
LIGHTER = 0.45          # blend toward white for negative charge


def make_trails(n, length=TRAIL_LENGTH):
    # a deque with maxlen drops the oldest point automatically
    return [deque(maxlen=length) for _ in range(n)]


def append_positions(trails, positions):
    for trail, p in zip(trails, positions):
        trail.append(np.array(p, dtype=float))  # copy, so later changes to positions can't alter history


def clear_trails(trails):
    for trail in trails:
        trail.clear()


def default_base_color(i):
    # temporary default: golden-ratio hue steps, distinct and the same every run
    hue = (i * 0.618033988749895) % 1.0
    return np.array(colorsys.hsv_to_rgb(hue, 0.85, 1.0)) * 255


def shade_for_charge(base, charge):
    base = np.asarray(base, dtype=float)
    if charge > 0:
        return base * DARKER
    if charge < 0:
        return base + (255 - base) * LIGHTER
    return base


def w_color(w, span, neg_color, neutral_color, pos_color):
    # neutral at w = 0, fully neg/pos colour at |w| >= span
    t = np.clip(np.asarray(w, dtype=float) / span, -1.0, 1.0)[..., None]
    target = np.where(t > 0, np.asarray(pos_color, dtype=float), np.asarray(neg_color, dtype=float))
    neutral = np.asarray(neutral_color, dtype=float)
    return neutral + (target - neutral) * np.abs(t)


def edge_colors(w_vertices, edges, span, neg_color, neutral_color, pos_color):
    # one colour per edge, from the mean w of its two end points; plain ints for pygame
    w_mid = (w_vertices[edges[:, 0]] + w_vertices[edges[:, 1]]) / 2
    return w_color(w_mid, span, neg_color, neutral_color, pos_color).astype(int).tolist()


def project_trail(points, w_dist, z_dist, min_denominator):
    # Same two-stage maths as project(), but the denominators are clamped instead of the point being culled,
    # so a trail point is always drawn. Points at or past the plane collapse toward the screen centre.
    w_scale = np.maximum(w_dist - points[:, 3], min_denominator) / w_dist
    xyz = points[:, :3] * w_scale[:, None]
    z_scale = np.maximum(z_dist - xyz[:, 2], min_denominator) / z_dist  # z after the w stage, as in project()
    return xyz[:, :2] * z_scale[:, None]


def trail_lines(trails, colors, camera_position, camera_orientation,
                w_dist, z_dist, min_denominator, pixels_per_unit, screen_center):
    """Return [(start_px, end_px, (r, g, b)), ...] for every trail segment.

    colors[i] is the final colour of object i's trail. Nothing is culled."""
    lines = []
    for i, trail in enumerate(trails):
        k = len(trail)
        if k < 2:
            continue
        points = np.array(trail)
        relative, _ = change_view_position(camera_position, points)
        # change_view_orientation returns its first output from its third argument
        view_points, _ = change_view_orientation(camera_orientation, relative, relative)
        screen_pts = project_trail(view_points, w_dist, z_dist, min_denominator) * pixels_per_unit + screen_center

        for j in range(1, k):
            brightness = MIN_BRIGHTNESS + (1 - MIN_BRIGHTNESS) * j / (k - 1)
            color = tuple(int(c * brightness) for c in colors[i])
            lines.append((screen_pts[j - 1], screen_pts[j], color))
    return lines