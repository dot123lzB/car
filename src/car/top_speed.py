"""Power-limited top speed on a level, straight road in still air.

At steady speed the power delivered at the wheel hubs equals the power absorbed
by aerodynamic drag and rolling resistance:

    P = v * (D + R)
    D = 0.5 * rho * CdA * v**2                   aerodynamic drag   [N]
    R = Crr * (m * g + 0.5 * rho * ClA * v**2)   rolling resistance [N]

Collecting powers of v gives a cubic with exactly one positive root:

    k3 * v**3 + k1 * v - P = 0
    k3 = 0.5 * rho * (CdA + Crr * ClA)           [kg/m]
    k1 = Crr * m * g                             [N]

The root uses the hyperbolic form of DLMF 4.43, case (c) (REFERENCES.md, S3).
It has no subtraction of nearly equal terms, unlike Cardano's formula.

Scope and limits
----------------
- SI units throughout. ClA is positive for downforce; lift is not modelled.
- P is wheel power, after thermal limits, driveline and inverter losses and
  auxiliary loads. It is not a catalogue peak output.
- The result holds only for a car limited by drag, on a straight long enough to
  settle. It is not the speed at the end of a circuit's straight.
- Crr is constant (on real tyres it rises with speed) and tyre slip losses are
  ignored. Both make the result slightly too high.
- CdA and ClA are constant: no active aerodynamics, ride-height or Mach effects.
- No wind, gradient, gearing, rev limit, speed limiter or tyre speed rating.
- Tyre grip does not constrain the result. Check `friction_to_hold_speed`.
"""

from dataclasses import dataclass, replace
from math import asinh, cbrt, isfinite, sinh, sqrt

STANDARD_GRAVITY = 9.80665  # m/s^2, exact by definition (REFERENCES.md, S1)
STANDARD_AIR_DENSITY = 1.225  # kg/m^3 at 15 degC and 101325 Pa (REFERENCES.md, S2)


@dataclass(frozen=True, slots=True, kw_only=True)
class RoadLoad:
    """Everything that sets the resistance of a car at steady speed.

    The bounds on mass and c_rr catch unit mistakes such as tonnes, percent or
    N/kN. They are not physical limits.
    """

    mass: float  # kg, as driven: car, fluids, occupants and luggage
    cd_a: float  # m^2, drag coefficient times reference area
    cl_a: float  # m^2, downforce coefficient times the same reference area
    c_rr: float  # -, rolling-resistance coefficient as a plain ratio
    air_density: float = STANDARD_AIR_DENSITY  # kg/m^3

    def __post_init__(self) -> None:
        if not 100 <= self.mass <= 10_000:
            raise ValueError(f"mass must be in kg, between 100 and 10000, got {self.mass}")
        if not 0 <= self.c_rr < 0.1:
            raise ValueError(f"c_rr must be a ratio from 0 to 0.1, not percent or N/kN, got {self.c_rr}")
        if not (isfinite(self.air_density) and self.air_density > 0):
            raise ValueError(f"air_density must be positive and finite, got {self.air_density}")
        for name in ("cd_a", "cl_a"):
            value = getattr(self, name)
            if not (isfinite(value) and value >= 0):
                raise ValueError(f"{name} must be zero or more and finite, got {value}")
        if self.cl_a > 0 and self.cd_a == 0:
            raise ValueError("downforce without drag is not physical")

    def drag(self, v: float) -> float:
        """Aerodynamic drag in N at speed v (m/s)."""
        return 0.5 * self.air_density * self.cd_a * v**2

    def normal_load(self, v: float) -> float:
        """Total vertical tyre load in N at speed v (m/s): weight plus downforce."""
        weight = self.mass * STANDARD_GRAVITY
        return weight + 0.5 * self.air_density * self.cl_a * v**2

    def resistance(self, v: float) -> float:
        """Drag plus rolling resistance in N at speed v (m/s)."""
        return self.drag(v) + self.c_rr * self.normal_load(v)


def top_speed(load: RoadLoad, wheel_power: float) -> float:
    """Speed in m/s at which wheel_power (W) balances the resistance."""
    if not (isfinite(wheel_power) and wheel_power > 0):
        raise ValueError(f"wheel_power must be positive and finite, got {wheel_power}")
    k3 = 0.5 * load.air_density * (load.cd_a + load.c_rr * load.cl_a)  # kg/m
    k1 = load.c_rr * load.mass * STANDARD_GRAVITY  # N
    if k3 == 0 and k1 == 0:
        raise ValueError("no resistance, so top speed is unbounded")
    if k1 == 0:
        return cbrt(wheel_power / k3)
    if k3 == 0:
        return wheel_power / k1
    b = 2.0 * sqrt(k1 / (3.0 * k3))
    return b * sinh(asinh(4.0 * wheel_power / (k3 * b**3)) / 3.0)


def friction_to_hold_speed(load: RoadLoad, v: float, driven_load_fraction: float) -> float:
    """Friction coefficient the driven tyres need to hold a steady speed v.

    Valid only without acceleration. An accelerating car puts its full thrust,
    P / v, through the driven tyres, which is far more at low speed.

    driven_load_fraction is the share of the total vertical load on the driven
    wheels at that speed, including downforce balance and load transfer. The
    result is slightly high: it counts the driven wheels' own rolling resistance
    as force at the contact patch.
    """
    if not 0 < driven_load_fraction <= 1:
        raise ValueError(f"driven_load_fraction must be in (0, 1], got {driven_load_fraction}")
    return load.resistance(v) / (driven_load_fraction * load.normal_load(v))


def reference_case() -> dict[str, float]:
    """Results for the synthetic reference case quoted in PROJECT_STATUS.md.

    Mass 1500 kg, CdA 0.75 m^2, ClA 1.5 m^2, Crr 0.012, wheel power 500 kW,
    60 % of the vertical load on the driven wheels. Not a real car.
    """
    load, power = RoadLoad(mass=1500.0, cd_a=0.75, cl_a=1.5, c_rr=0.012), 500e3
    v = top_speed(load, power)
    return {
        "top_speed": v,  # m/s
        "gain_power_up_10": top_speed(load, 1.1 * power) / v - 1,
        "gain_cd_a_down_10": top_speed(replace(load, cd_a=0.9 * load.cd_a), power) / v - 1,
        "gain_mass_down_10": top_speed(replace(load, mass=0.9 * load.mass), power) / v - 1,
        "friction_to_hold": friction_to_hold_speed(load, v, 0.60),
    }


def main() -> None:
    """Print the reference case."""
    r = reference_case()
    print("架空の検証用入力による結果(実在車の値ではない)")
    print(f"  最高速                     {r['top_speed']:.2f} m/s ({r['top_speed'] * 3.6:.2f} km/h)")
    print(f"  出力を10%増やす            最高速 {100 * r['gain_power_up_10']:+.2f}%")
    print(f"  CdAを10%減らす             最高速 {100 * r['gain_cd_a_down_10']:+.2f}%")
    print(f"  質量を10%減らす            最高速 {100 * r['gain_mass_down_10']:+.2f}%")
    print(f"  最高速の維持に必要な摩擦係数 {r['friction_to_hold']:.3f}")


if __name__ == "__main__":
    main()
