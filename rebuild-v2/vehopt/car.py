"""The reference car (brief section 2).

Every number here is fixed by the brief. Nothing in this module is tunable.
"""
import math

import numpy as np

MASS = 1144.0            # kg
CD = 0.321               # drag coefficient
AREA = 1.9               # frontal area, m^2
RHO = 1.225              # air density, kg/m^3
CRR = 0.013              # rolling resistance coefficient
G = 9.81                 # m/s^2

RIM_DIAMETER = 0.4064    # 16 in, in metres
SIDEWALL = 0.1072        # m, counted twice
TYRE_DIAMETER = RIM_DIAMETER + 2 * SIDEWALL   # 0.6208 m
TYRE_RADIUS = TYRE_DIAMETER / 2
TYRE_CIRCUMFERENCE = math.pi * TYRE_DIAMETER

# Index 0 is 1st gear, index 5 is 6th gear.
GEAR_RATIOS = np.array([3.417, 1.958, 1.276, 0.943, 0.757, 0.634])
FINAL_DRIVE = 3.941
TOP_GEAR = len(GEAR_RATIOS) - 1

DT = 0.1                 # s, fixed time step
DOWNSHIFT_RPM = 700.0

RPM_GRID = np.arange(1000.0, 6501.0, 100.0)   # 56 points

TORQUE_NM = np.array([
    119, 135.2, 148.8, 160.2, 170, 170, 170, 170, 170, 170, 170, 170, 170,
    170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170,
    170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 169.9, 169.6,
    169.1, 168.3, 167.4, 166.2, 164.9, 163.3, 161.5, 159.5, 156.9,
    154.1, 151.5, 148.9, 146.4, 143.4, 139.4, 134.4, 128.5, 121.6,
], dtype=float)

POWER_KW = np.array([
    12.5, 15.6, 18.7, 21.8, 24.9, 26.7, 28.5, 30.3, 32, 33.8, 35.6, 37.4,
    39.2, 40.9, 42.7, 44.5, 46.3, 48.1, 49.8, 51.6, 53.4, 55.2, 57,
    58.7, 60.5, 62.3, 64.1, 65.9, 67.7, 69.4, 71.2, 73, 74.8, 76.6,
    78.3, 80.1, 81.8, 83.5, 85, 86.4, 87.7, 88.8, 89.8, 90.6, 91.3,
    91.9, 92, 92, 92, 92, 92, 91.6, 90.5, 88.7, 86.1, 82.8,
], dtype=float)

assert len(RPM_GRID) == len(TORQUE_NM) == len(POWER_KW) == 56

# Constant groups. They are computed once, left to right, and shared by the
# scalar and the batch simulators so both do exactly the same arithmetic.
DRAG_K = 0.5 * RHO * CD * AREA          # N per (m/s)^2


def torque(rpm):
    """Full-load torque (N m). Linear interpolation, end values held."""
    return np.interp(rpm, RPM_GRID, TORQUE_NM)


def power_kw(rpm):
    """Full-load power (kW). Linear interpolation, end values held."""
    return np.interp(rpm, RPM_GRID, POWER_KW)


def efficiency(rpm):
    """Engine efficiency at the engine speed rounded to the nearest 100 rpm.

    eff = max(-2.2e-8 r^2 + 2.3e-4 r + 0.18, 0), with r = round(rpm, -2).
    Works on scalars and arrays. np.round rounds exact halves to even.
    """
    r = np.round(rpm, -2)
    return np.maximum(-2.2e-8 * r * r + 2.3e-4 * r + 0.18, 0.0)
