"""Car parameters and engine curves (brief section 2)."""

import math

MASS = 1144.0            # kg
CD = 0.321               # drag coefficient
AREA = 1.9               # frontal area, m^2
RHO = 1.225              # air density, kg/m^3
CRR = 0.013              # rolling resistance coefficient
G = 9.81                 # m/s^2

RIM_DIAMETER = 0.4064    # 16 in
SIDEWALL = 0.1072
TYRE_DIAMETER = RIM_DIAMETER + 2 * SIDEWALL   # 0.6208 m
TYRE_RADIUS = TYRE_DIAMETER / 2
TYRE_CIRCUMFERENCE = math.pi * TYRE_DIAMETER

GEAR_RATIOS = (3.417, 1.958, 1.276, 0.943, 0.757, 0.634)
FINAL_DRIVE = 3.941

RPM_MIN = 1000.0
RPM_MAX = 6500.0
RPM_STEP = 100.0

TORQUE_NM = (
    119, 135.2, 148.8, 160.2, 170, 170, 170, 170, 170, 170, 170, 170, 170,
    170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170,
    170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 169.9, 169.6,
    169.1, 168.3, 167.4, 166.2, 164.9, 163.3, 161.5, 159.5, 156.9,
    154.1, 151.5, 148.9, 146.4, 143.4, 139.4, 134.4, 128.5, 121.6,
)

POWER_KW = (
    12.5, 15.6, 18.7, 21.8, 24.9, 26.7, 28.5, 30.3, 32, 33.8, 35.6, 37.4,
    39.2, 40.9, 42.7, 44.5, 46.3, 48.1, 49.8, 51.6, 53.4, 55.2, 57,
    58.7, 60.5, 62.3, 64.1, 65.9, 67.7, 69.4, 71.2, 73, 74.8, 76.6,
    78.3, 80.1, 81.8, 83.5, 85, 86.4, 87.7, 88.8, 89.8, 90.6, 91.3,
    91.9, 92, 92, 92, 92, 92, 91.6, 90.5, 88.7, 86.1, 82.8,
)

assert len(TORQUE_NM) == 56 and len(POWER_KW) == 56

RPM_GRID = tuple(RPM_MIN + RPM_STEP * i for i in range(56))


def _interp(rpm, table):
    """Linear interpolation on the 100 rpm grid, holding the end values outside it.

    Same result as numpy.interp(rpm, RPM_GRID, table), written with plain floats
    because it sits in the simulation's inner loop.
    """
    if rpm <= RPM_MIN:
        return float(table[0])
    if rpm >= RPM_MAX:
        return float(table[-1])
    u = (rpm - RPM_MIN) / RPM_STEP
    i = int(u)
    if i >= 55:
        return float(table[-1])
    f = u - i
    return table[i] + (table[i + 1] - table[i]) * f


def torque(rpm):
    """Full-load torque in N m at an engine speed."""
    return _interp(rpm, TORQUE_NM)


def power_kw(rpm):
    """Full-load power in kW at an engine speed."""
    return _interp(rpm, POWER_KW)


def round_rpm(rpm):
    """Round to the nearest 100 rpm, halves rounding up (see DECISIONS.md)."""
    return math.floor(rpm / 100.0 + 0.5) * 100.0


def efficiency(rpm):
    """eff(rpm) = max(-2.2e-8 rpm^2 + 2.3e-4 rpm + 0.18, 0), at rpm rounded to 100."""
    r = round_rpm(rpm)
    return max(-2.2e-8 * r * r + 2.3e-4 * r + 0.18, 0.0)
