"""Mission feasibility helpers checked by hand arithmetic and independent numerics."""

import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from car.mission_check import (
    air_density,
    battery_mass,
    cooling_capacity_ratio,
    drag_and_downforce_area,
    extra_load_for_grip,
    main,
    mean_acceleration,
    mean_braking,
    mission_numbers,
    wheel_power_at_speed,
)
from car.top_speed import RoadLoad, top_speed


def test_drag_and_downforce_area_by_hand():
    # q = 0.5 * 1.25 * 100^2 = 6250 Pa, so 12500 N is 2.0 m^2, and L/D 2.5 gives 0.8 m^2
    assert drag_and_downforce_area(12500.0, 100.0, 2.5, 1.25) == pytest.approx((0.8, 2.0), rel=1e-14)


def test_wheel_power_is_the_inverse_of_top_speed():
    load = RoadLoad(mass=1000.0, cd_a=0.8, cl_a=2.0, c_rr=0.01, air_density=1.25)
    assert wheel_power_at_speed(load, 100.0) == pytest.approx(522306.65, rel=1e-13)  # hand case of test_top_speed.py
    assert top_speed(load, wheel_power_at_speed(load, 73.0)) == pytest.approx(73.0, rel=1e-13)


def test_mean_acceleration():
    # 10 m/s^2 over 0.2 m gives 2 m/s at the start of the clock; 2 s later the speed is 22 m/s
    assert mean_acceleration(22.0, 2.0, rollout=0.2) == pytest.approx(10.0, rel=1e-13)
    assert mean_acceleration(30.0, 3.0, rollout=0.0) == pytest.approx(10.0, rel=1e-13)
    numeric = brentq(lambda a: a * 1.72 + (2 * a * 0.3048) ** 0.5 - 100 / 3.6, 0.1, 100, xtol=1e-13)
    assert mean_acceleration(100 / 3.6, 1.72) == pytest.approx(numeric, rel=1e-11)


def test_mean_braking_by_hand():
    assert mean_braking(20.0, 20.0) == pytest.approx(10.0, rel=1e-14)


def test_extra_load_for_grip():
    assert extra_load_for_grip(2 * 9.80665, 1.0) == pytest.approx(1.0, rel=1e-14)
    assert extra_load_for_grip(5.0, 1.0) == 0.0


def test_air_density_against_table_and_hydrostatics():
    assert air_density(0.0) == pytest.approx(1.225, abs=5e-6)
    assert air_density(11_000.0) == pytest.approx(0.3639, abs=5e-5)  # published tropopause value

    def hydrostatic(h, p):  # dp/dh = -rho g, with rho = p / (R T)
        return -p * 9.80665 / (287.053 * (288.15 - 0.0065 * h))

    pressure = solve_ivp(hydrostatic, (0.0, 5913.0), [101325.0], rtol=1e-11, atol=1e-8).y[0, -1]
    assert air_density(5913.0) == pytest.approx(pressure / (287.053 * (288.15 - 0.0065 * 5913.0)), rel=1e-9)


def test_cooling_and_battery_by_hand():
    assert cooling_capacity_ratio(60, 50, 35) == pytest.approx(0.4, rel=1e-14)
    assert battery_mass(100 * 3.6e6, 200 * 3600.0) == pytest.approx(500.0, rel=1e-14)


def test_mission_numbers_match_research_plan(capsys):
    """Pins the figures quoted in RESEARCH_PLAN.md, section 2.5. Change both together."""
    n = mission_numbers()
    kmh = 3.6
    assert n["power_low_drag"] / 1e6 == pytest.approx(0.90, abs=0.005)
    assert n["power_winged"] / 1e6 == pytest.approx(2.91, abs=0.005)
    assert (n["cd_a_low_drag"], n["cd_a_winged"]) == pytest.approx((0.52, 1.65), abs=0.005)
    assert (n["s10_speed_low"] * kmh, n["s10_speed_high"] * kmh) == pytest.approx((322, 335), abs=0.5)
    assert n["fan_equals_wing_speed"] * kmh == pytest.approx(290, abs=0.5)
    assert (n["launch_road"] / 9.80665, n["stop_road"] / 9.80665) == pytest.approx((1.47, 1.41), abs=0.005)
    assert (n["extra_load_launch"], n["extra_load_3g"]) == pytest.approx((0.13, 1.31), abs=0.005)
    assert (n["cooling_60"], n["cooling_105"]) == pytest.approx((0.40, 0.79), abs=0.005)
    assert n["density_ratio_high_road"] == pytest.approx(0.54, abs=0.005)
    assert (n["range_energy_low"] / 3.6e6, n["range_energy_high"] / 3.6e6) == pytest.approx((130, 235), abs=0.5)
    assert (n["range_pack_low"], n["range_pack_high"]) == pytest.approx((324, 1176), abs=0.5)
    assert (n["run_energy_low"] / 3.6e6, n["run_energy_high"] / 3.6e6) == pytest.approx((120, 150), abs=0.5)

    main()
    printed = capsys.readouterr().out
    for quoted in ("0.90 MW", "2.91 MW", "322〜335 km/h", "290 km/h", "1.47 G", "1.41 G", "0.54", "130〜235 kWh", "324〜1176 kg", "120〜150 kWh"):
        assert quoted in printed


@pytest.mark.parametrize(
    "call",
    [
        lambda: mean_acceleration(0.0, 1.0),
        lambda: mean_acceleration(10.0, 1.0, rollout=-0.1),
        lambda: mean_braking(10.0, float("nan")),
        lambda: air_density(-1.0),
        lambda: air_density(11_001.0),
        lambda: cooling_capacity_ratio(45, 50, 35),
        lambda: cooling_capacity_ratio(60, 30, 35),
        lambda: battery_mass(1.0, 0.0),
        lambda: extra_load_for_grip(10.0, 0.0),
    ],
)
def test_rejects_unusable_inputs(call):
    with pytest.raises(ValueError):
        call()
