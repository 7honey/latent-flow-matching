"""Fit a time-dependent conditional vector field in a 2-D latent space."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from math import hypot
from random import Random
from statistics import fmean

CENTERS = {"left": (-2.0, 0.5), "right": (2.0, -0.5)}
TARGET_STD = 0.35


@dataclass(frozen=True)
class Velocity:
    slope: float
    intercept: float

    def __call__(self, x):
        return self.slope * x + self.intercept


def fit_axis(pairs, t):
    """Regress target velocity x1 - x0 on the interpolated position x(t)."""
    positions = [(1 - t) * x0 + t * x1 for x0, x1 in pairs]
    velocities = [x1 - x0 for x0, x1 in pairs]
    xbar, vbar = fmean(positions), fmean(velocities)
    variance = sum((x - xbar) ** 2 for x in positions)
    covariance = sum((x - xbar) * (v - vbar) for x, v in zip(positions, velocities))
    slope = covariance / variance if variance > 1e-12 else 0.0
    return Velocity(slope, vbar - slope * xbar)


def fit(steps=24, count=1024, seed=11):
    """Fit independent affine heads for each condition, time step and axis."""
    if steps < 1 or count < 2:
        raise ValueError("Need positive steps and at least two training pairs")
    rng = Random(seed)
    field = {}
    for label, center in CENTERS.items():
        axes = [[(rng.gauss(0, 1), rng.gauss(mu, TARGET_STD)) for _ in range(count)]
                for mu in center]
        field[label] = [tuple(fit_axis(axis, k / steps) for axis in axes)
                        for k in range(steps)]
    return field


def generate(field, label, count=128, seed=42):
    if label not in field or count < 1 or not field[label]:
        raise ValueError("Unknown label, empty field or invalid sample count")
    rng = Random(seed)
    path = field[label]
    dt = 1 / len(path)
    points = []
    for _ in range(count):
        x, y = rng.gauss(0, 1), rng.gauss(0, 1)
        for vx, vy in path:
            x, y = x + dt * vx(x), y + dt * vy(y)
        points.append((x, y))
    return points


def summarize(points, center):
    """Coverage counts occupied quadrants around the known target center."""
    mx, my = (fmean(column) for column in zip(*points))
    spread = fmean(hypot(x - mx, y - my) for x, y in points)
    quadrants = {(x >= center[0], y >= center[1]) for x, y in points}
    return {"mean": (round(mx, 3), round(my, 3)), "spread": round(spread, 3),
            "quadrants": len(quadrants)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=24)
    parser.add_argument("--seeds", nargs="+", type=int, default=[7, 42])
    args = parser.parse_args()
    learned = fit(steps=args.steps)
    for seed in args.seeds:
        for label, center in CENTERS.items():
            print(seed, label, summarize(generate(learned, label, seed=seed), center))
