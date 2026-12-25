"""Closed-form top speed checked against hand arithmetic, limits and numerics.

Every input here is a round number or a random draw. None describes a real car.
"""

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from car.top_speed import RoadLoad, friction_to_hold_speed, main, reference_case, top_speed

# Chosen so that every force at 100 m/s can be written down by hand:
#   drag      0.5 * 1.25 * 0.8 * 100^2          =  5000      N
#   weight    1000 * 9.80665                    =  9806.65   N
#   downforce 0.5 * 1.25 * 2.0 * 100^2          = 12500      N
#   rolling   0.01 * (9806.65 + 12500)          =   223.0665 N
HAND_CASE = RoadLoad(mass=1000.0, cd_a=0.8, cl_a=2.0, c_rr=0.01, air_density=1.25)
HAND_FORCE = 5223.0665  # N
HAND_LOAD = 22306.65  # N


def written_out_force(load: RoadLoad, v: float) -> float:
    """Drag plus rolling resistance, written again so that the numerical checks
    below do not reuse the code under test."""
    q = load.air_density * v * v / 2
    return q * load.cd_a + load.c_rr * (load.mass * 9.80665 + q * load.cl_a)


def random_cases(count: int = 200) -> list[tuple[RoadLoad, float]]:
    rng = np.random.default_rng(20261225)
    return [
        (
            RoadLoad(
                mass=rng.uniform(500, 3000),
                cd_a=rng.uniform(0.3, 2.0),
                cl_a=rng.uniform(0, 8),
                c_rr=rng.uniform(0.005, 0.03),
                air_density=rng.uniform(0.9, 1.3),
            ),
            10 ** rng.uniform(4, 6.5),
        )
        for _ in range(count)
    ]


def test_hand_calculation():
    assert top_speed(HAND_CASE, 100.0 * HAND_FORCE) == pytest.approx(100.0, rel=1e-13)


def test_power_balance_closes():
    for load, power in random_cases():
        v = top_speed(load, power)
        assert v * load.resistance(v) == pytest.approx(power, rel=1e-12)


def test_agrees_with_bracketing_root_finder():
    for load, power in random_cases():
        numeric = brentq(lambda v: v * written_out_force(load, v) - power, 1e-3, 1e4, xtol=1e-12, rtol=1e-14)
        assert top_speed(load, power) == pytest.approx(numeric, rel=1e-11)


def test_acceleration_run_settles_at_top_speed():
    """Integrate m dv/dt = P/v - F(v), which never uses the cubic."""
    load, power = RoadLoad(mass=1500.0, cd_a=0.75, cl_a=1.5, c_rr=0.012), 500e3

    def acceleration(_t, v):
        return (power / v - written_out_force(load, v)) / load.mass

    run = solve_ivp(acceleration, (0.0, 400.0), [30.0], method="DOP853", rtol=1e-11, atol=1e-11)
    speeds = run.y[0]
    assert run.success
    assert np.all(np.diff(speeds) > -1e-8)
    assert speeds[-1] == pytest.approx(top_speed(load, power), rel=1e-8)


def test_limit_without_rolling_resistance():
    load = RoadLoad(mass=1500.0, cd_a=0.75, cl_a=1.5, c_rr=0.0)
    assert top_speed(load, 500e3) == pytest.approx((2 * 500e3 / (1.225 * 0.75)) ** (1 / 3), rel=1e-14)
    # A tiny coefficient must approach the same limit through the general branch.
    nearly = RoadLoad(mass=1500.0, cd_a=0.75, cl_a=1.5, c_rr=1e-12)
    assert top_speed(nearly, 500e3) == pytest.approx(top_speed(load, 500e3), rel=1e-10)


def test_limit_without_aerodynamic_loads():
    load = RoadLoad(mass=1500.0, cd_a=0.0, cl_a=0.0, c_rr=0.012)
    assert top_speed(load, 1e3) == pytest.approx(1e3 / (0.012 * 1500.0 * 9.80665), rel=1e-14)
    nearly = RoadLoad(mass=1500.0, cd_a=1e-12, cl_a=0.0, c_rr=0.012)
    assert top_speed(nearly, 1e3) == pytest.approx(top_speed(load, 1e3), rel=1e-10)


def test_friction_to_hold_speed_hand_calculation():
    expected = HAND_FORCE / (0.5 * HAND_LOAD)
    assert friction_to_hold_speed(HAND_CASE, 100.0, 0.5) == pytest.approx(expected, rel=1e-13)
    # All-wheel drive puts the whole vertical load on driven tyres.
    assert friction_to_hold_speed(HAND_CASE, 100.0, 1.0) == pytest.approx(HAND_FORCE / HAND_LOAD, rel=1e-13)


def test_reference_case_matches_project_status(capsys):
    """Pins the figures quoted in PROJECT_STATUS.md. Change both together.

    Expected values come from the independent recalculation in the Gate 2 review.
    """
    result = reference_case()
    assert result["top_speed"] == pytest.approx(100.829385, abs=1e-6)
    assert result["gain_power_up_10"] == pytest.approx(0.033053, abs=1e-6)
    assert result["gain_cd_a_down_10"] == pytest.approx(0.034408, abs=1e-6)
    assert result["gain_mass_down_10"] == pytest.approx(0.001215, abs=1e-6)
    assert result["friction_to_hold"] == pytest.approx(0.3436, abs=1e-4)

    main()
    printed = capsys.readouterr().out
    for quoted in ("100.83 m/s", "362.99 km/h", "+3.31%", "+3.44%", "+0.12%", "0.344"):
        assert quoted in printed


@pytest.mark.parametrize(
    "changes",
    [
        {"mass": 0.0},
        {"mass": 1.5},  # tonnes
        {"mass": float("nan")},
        {"mass": float("inf")},
        {"air_density": 0.0},
        {"air_density": float("inf")},
        {"c_rr": -0.01},
        {"c_rr": 1.2},  # percent
        {"c_rr": float("nan")},
        {"cd_a": -0.1},
        {"cd_a": float("inf")},
        {"cl_a": -0.5},
        {"cl_a": float("nan")},
        {"cd_a": 0.0},  # leaves downforce without drag
    ],
)
def test_rejects_unphysical_car(changes):
    values = {"mass": 1500.0, "cd_a": 0.75, "cl_a": 1.5, "c_rr": 0.012, **changes}
    with pytest.raises(ValueError):
        RoadLoad(**values)


@pytest.mark.parametrize("power", [0.0, -1.0, float("nan"), float("inf")])
def test_rejects_unusable_power(power):
    with pytest.raises(ValueError):
        top_speed(HAND_CASE, power)


@pytest.mark.parametrize("fraction", [0.0, -0.5, 1.01, float("nan")])
def test_rejects_impossible_driven_share(fraction):
    with pytest.raises(ValueError):
        friction_to_hold_speed(HAND_CASE, 50.0, fraction)


def test_rejects_car_without_resistance():
    with pytest.raises(ValueError):
        top_speed(RoadLoad(mass=1500.0, cd_a=0.0, cl_a=0.0, c_rr=0.0), 500e3)
