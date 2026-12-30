"""How wide the filament tube can bend on its way into the K2 Plus extruder, under the stock lid.

Side view, mm. x: along the tube's way in, 0 at the extruder's inlet, negative back toward the chain.
z: up from the mouth of the stock push-fit fitting. The tube goes into the fitting straight down.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

TUBE_D = 4.0
FILAMENT_D = 1.75
LID_AIR = 3.0        # pencil: air kept between the lid and whatever is highest
ROOF = 1.5           # the guide's wall over the tube
MOUTH_STRAIGHT = 5.0  # pencil: straight tube above the stock fitting, so its collet grips square
FITTING_H = 10.0     # pencil, from Creality's photo: what a front cover without the fitting would give back
SEAT_STRAIGHT = 2.0  # pencil: straight tube above the bare seat
CHAIN_Z = 19.0       # pencil: the tube's centre where it lies on the chain, from the published cover's mesh and Creality's photo


def stretch(radius: float) -> float:
    """How far the filament's outer skin is stretched round a bend, in percent, if it was straight before."""
    return 100 * FILAMENT_D / (2 * radius)


def guided_radius(headroom: float, sunk: bool = False) -> float:
    """The widest quarter circle a printed guide can hold between the inlet and the lid."""
    top = headroom - LID_AIR - ROOF - TUBE_D / 2
    return top + FITTING_H - SEAT_STRAIGHT if sunk else top - MOUTH_STRAIGHT


def free_tube(headroom: float, clip_x: float, length: float, n: int = 36):
    """The shape a springy tube takes between the fitting and a clip that holds it level on the chain, under the lid.
    Least bending energy, ends held in place and direction. Returns its points and its tightest bend radius."""
    ds = (length - MOUTH_STRAIGHT) / n
    top = headroom - LID_AIR - TUBE_D / 2

    def points(a):
        return (np.r_[0, np.cumsum(np.cos(a)) * ds], MOUTH_STRAIGHT + np.r_[0, np.cumsum(np.sin(a)) * ds])

    def bends(a):   # held straight up at the fitting, level at the clip
        return np.diff(np.r_[np.pi / 2, a, np.pi])

    t, tri, best = np.linspace(0, 1, n), np.tri(n), None
    for turn, over in ((2.5, 0.35), (1.5, 0.1), (3.5, 0.8)):   # several first guesses: a long tube has more than one resting shape
        start = np.pi / 2 * (1 + np.minimum(1, t * turn)) + over * np.sin(np.pi * np.clip((t - .3) / .7, 0, 1))
        r = minimize(
            lambda a: np.sum(bends(a) ** 2) * 100, start,
            jac=lambda a: -200 * np.diff(bends(a)), method="SLSQP", options={"maxiter": 400, "ftol": 1e-9},
            constraints=[
                {"type": "eq", "fun": lambda a: (np.array([p[-1] for p in points(a)]) - (clip_x, CHAIN_Z)) / 10,
                 "jac": lambda a: np.array([-np.sin(a), np.cos(a)]) * ds / 10},
                {"type": "ineq", "fun": lambda a: (top - points(a)[1][1:]) / 10, "jac": lambda a: -tri * np.cos(a) * ds / 10},
            ])
        if r.success and (best is None or r.fun < best.fun):
            best = r
    if best is None:
        return None, 0.0
    x, z = points(best.x)
    return np.column_stack([np.r_[0, x], np.r_[0, z]]), ds / np.abs(bends(best.x)).max()


if __name__ == "__main__":
    print("headroom, fitting to lid | A | B")
    for h in (30, 35, 40, 45, 50):
        print(f"{h} | {guided_radius(h):.1f} | {guided_radius(h, sunk=True):.1f}")
    print("free tube at 40, clip 90 back: length | tightest radius")
    for length in range(100, 141, 5):
        print(f"{length} | {free_tube(40, -90, length)[1]:.1f}")
