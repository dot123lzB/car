"""First-order checks of the mission targets in RESEARCH_PLAN.md, section 2.

Each function answers one question: what does a target demand, or what does a
harsh environment take away? They use closed-form physics only. They show which
targets pull against each other. They do not show that a car can be built.

All quantities are SI. Inputs marked "estimate" have no source; the others carry
an ID from REFERENCES.md.
"""

from math import isfinite, sqrt

from car.top_speed import STANDARD_GRAVITY, RoadLoad, top_speed

KMH = 1 / 3.6  # m/s per km/h
MPH = 0.44704  # m/s per mph, exact by definition of the international mile
KWH = 3.6e6  # J
METRIC_HORSEPOWER = 735.49875  # W, 75 kgf m/s
ONE_FOOT = 0.3048  # m, rollout allowed in most published acceleration times

# Standard atmosphere, troposphere (0 to 11 km). Sea-level values: REFERENCES.md, S2
SEA_LEVEL_TEMPERATURE = 288.15  # K
SEA_LEVEL_PRESSURE = 101325.0  # Pa
LAPSE_RATE = 0.0065  # K/m
GAS_CONSTANT_AIR = 287.053  # J/(kg K)


def _positive(**values: float) -> None:
    for name, value in values.items():
        if not (isfinite(value) and value > 0):
            raise ValueError(f"{name} must be positive and finite, got {value}")


def drag_and_downforce_area(downforce: float, v: float, lift_to_drag: float, air_density: float) -> tuple[float, float]:
    """CdA and ClA in m^2 from a published downforce (N), its speed and L/D."""
    _positive(downforce=downforce, v=v, lift_to_drag=lift_to_drag, air_density=air_density)
    cl_a = downforce / (0.5 * air_density * v**2)
    return cl_a / lift_to_drag, cl_a


def wheel_power_at_speed(load: RoadLoad, v: float) -> float:
    """Wheel power in W needed to hold speed v on a level road."""
    _positive(v=v)
    return v * load.resistance(v)


def mean_acceleration(v: float, time: float, rollout: float = ONE_FOOT) -> float:
    """Constant acceleration in m/s^2 that gives a published 0-to-v time.

    The clock starts after `rollout` metres, when the car already moves at
    sqrt(2 * a * rollout). Solving v = a * t + sqrt(2 * a * rollout) for a:
    """
    _positive(v=v, time=time)
    if not (isfinite(rollout) and rollout >= 0):
        raise ValueError(f"rollout must be zero or more and finite, got {rollout}")
    root = (sqrt(2 * rollout + 4 * v * time) - sqrt(2 * rollout)) / (2 * time)
    return root**2


def mean_braking(v: float, distance: float) -> float:
    """Constant deceleration in m/s^2 that stops from v within distance."""
    _positive(v=v, distance=distance)
    return v**2 / (2 * distance)


def extra_load_for_grip(acceleration: float, friction: float) -> float:
    """Extra tyre load, as a multiple of weight, needed to reach an acceleration.

    Assumes every wheel works at the same friction coefficient: braking, or
    acceleration with ideal four-wheel drive. Zero means weight alone suffices.
    """
    _positive(acceleration=acceleration, friction=friction)
    return max(0.0, acceleration / (friction * STANDARD_GRAVITY) - 1.0)


def air_density(altitude: float) -> float:
    """Standard-atmosphere density in kg/m^3 at 0 to 11 000 m."""
    if not 0 <= altitude <= 11_000:
        raise ValueError(f"altitude must be between 0 and 11000 m, got {altitude}")
    temperature = SEA_LEVEL_TEMPERATURE - LAPSE_RATE * altitude
    exponent = STANDARD_GRAVITY / (GAS_CONSTANT_AIR * LAPSE_RATE)
    pressure = SEA_LEVEL_PRESSURE * (temperature / SEA_LEVEL_TEMPERATURE) ** exponent
    return pressure / (GAS_CONSTANT_AIR * temperature)


def cooling_capacity_ratio(coolant: float, ambient_hot: float, ambient_mild: float) -> float:
    """Heat a given radiator rejects on a hot day, relative to a mild day.

    Heat flow is proportional to coolant minus air temperature at equal air
    flow. Temperatures share one unit (degC or K).
    """
    if not ambient_mild < ambient_hot < coolant:
        raise ValueError("need ambient_mild < ambient_hot < coolant")
    return (coolant - ambient_hot) / (coolant - ambient_mild)


def battery_mass(energy: float, specific_energy: float) -> float:
    """Pack mass in kg for a usable energy (J) at a usable pack energy (J/kg)."""
    _positive(energy=energy, specific_energy=specific_energy)
    return energy / specific_energy


def mission_numbers() -> dict[str, float]:
    """Every calculated figure quoted in RESEARCH_PLAN.md, section 2.5.

    Published inputs carry their REFERENCES.md ID. The rest are estimates and
    are named as such in the document.
    """
    sea_level = air_density(0.0)
    crr, friction = 0.015, 1.3  # estimates: tyre at very high speed; road-legal semi-slick

    # Top speed against downforce, for a 1500 kg car (estimate)
    record_speed = 503.17 * KMH  # S4
    low_drag = RoadLoad(mass=1500.0, cd_a=0.278 * 1.88, cl_a=0.0, c_rr=crr)  # body shape: S7
    cd_a, cl_a = drag_and_downforce_area(2470.0 * STANDARD_GRAVITY, 200 * MPH, 3.0, sea_level)  # S10
    winged = RoadLoad(mass=1500.0, cd_a=cd_a, cl_a=cl_a, c_rr=crr)

    # Do the published figures of S10 agree with each other? 1250 PS, 1620 kg dry plus
    # 155 kg of fluids and driver (estimate), driveline efficiency 0.85 to 0.95 (estimate).
    s10_car = RoadLoad(mass=1775.0, cd_a=cd_a, cl_a=cl_a, c_rr=crr)
    s10_power = 1250 * METRIC_HORSEPOWER

    launch_road = mean_acceleration(100 * KMH, 1.72)  # S5
    # Range of S12 (960 km) at two published consumptions: its own, and the hypercar S6
    range_energy_low = 960e3 * 13.5 * KWH / 100e3
    range_energy_high = 960e3 * 120 * KWH / 490e3
    run_distance = 180 * KMH * 20 * 60  # 20 min at a mean 180 km/h (estimate)
    return {
        "cd_a_low_drag": low_drag.cd_a,  # m^2
        "cd_a_winged": cd_a,  # m^2
        "cl_a_winged": cl_a,  # m^2
        "power_low_drag": wheel_power_at_speed(low_drag, record_speed),  # W
        "power_winged": wheel_power_at_speed(winged, record_speed),  # W
        "s10_speed_low": top_speed(s10_car, 0.85 * s10_power),  # m/s
        "s10_speed_high": top_speed(s10_car, 0.95 * s10_power),  # m/s
        "fan_equals_wing_speed": sqrt(2 * 2000.0 * STANDARD_GRAVITY / (sea_level * cl_a)),  # m/s; fan S11, wing S10
        "launch_road": launch_road,  # m/s^2
        "launch_track": mean_acceleration(60 * MPH, 1.55),  # m/s^2, S11
        "stop_road": mean_braking(100 * KMH, 28.0),  # m/s^2, S9
        "extra_load_launch": extra_load_for_grip(launch_road, friction),  # multiple of weight
        "extra_load_3g": extra_load_for_grip(3 * STANDARD_GRAVITY, friction),  # multiple of weight, 3 g from S11
        "cooling_60": cooling_capacity_ratio(60, 50, 35),  # 60 degC coolant (estimate)
        "cooling_105": cooling_capacity_ratio(105, 50, 35),  # 105 degC coolant (estimate)
        "density_ratio_high_road": air_density(5913.0) / sea_level,  # S14
        "range_energy_low": range_energy_low,  # J
        "range_energy_high": range_energy_high,  # J
        "range_pack_low": battery_mass(range_energy_low, 400 * 3600.0),  # kg at 400 Wh/kg (estimate)
        "range_pack_high": battery_mass(range_energy_high, 200 * 3600.0),  # kg at 200 Wh/kg (estimate)
        "run_distance": run_distance,  # m
        "run_energy_low": run_distance / 50e3 * 100 * KWH,  # J; S11: 100 kWh lasts 40 to 50 km
        "run_energy_high": run_distance / 40e3 * 100 * KWH,  # J
    }


def main() -> None:
    """Print the figures quoted in RESEARCH_PLAN.md, section 2.5."""
    n, g = mission_numbers(), STANDARD_GRAVITY
    print("ミッション目標の一次確認(公表値と推定値による閉形式の計算)")
    print("最高速503.17 km/hに必要な車輪出力")
    print(f"  低抗力の車体         {n['power_low_drag'] / 1e6:.2f} MW (CdA {n['cd_a_low_drag']:.2f} m^2)")
    print(f"  高ダウンフォースの車体 {n['power_winged'] / 1e6:.2f} MW (CdA {n['cd_a_winged']:.2f}, ClA {n['cl_a_winged']:.2f} m^2)")
    print(f"  S10の公表値から計算した最高速 {n['s10_speed_low'] / KMH:.0f}〜{n['s10_speed_high'] / KMH:.0f} km/h (公表値330 km/h)")
    print(f"ファン2,000 kgと翼がつり合う速度 {n['fan_equals_wing_speed'] / KMH:.0f} km/h")
    print("加速・制動・旋回")
    print(f"  0-100 km/h 1.72秒 平均{n['launch_road'] / g:.2f} G, 0-60 mph 1.55秒 平均{n['launch_track'] / g:.2f} G")
    print(f"  100-0 km/h 28 m   平均{n['stop_road'] / g:.2f} G")
    print(f"  必要な追加荷重(摩擦係数1.3) 1.72秒: 車重の{n['extra_load_launch']:.2f}倍, 3 G: 車重の{n['extra_load_3g']:.2f}倍")
    print("環境")
    print(f"  外気50度の放熱能力(35度比) 冷却水60度: {n['cooling_60']:.2f}, 105度: {n['cooling_105']:.2f}")
    print(f"  標高5,913 mの空気密度(海面比) {n['density_ratio_high_road']:.2f}")
    print("エネルギー")
    print(f"  航続960 km: {n['range_energy_low'] / KWH:.0f}〜{n['range_energy_high'] / KWH:.0f} kWh, 電池{n['range_pack_low']:.0f}〜{n['range_pack_high']:.0f} kg")
    print(f"  連続走行20分({n['run_distance'] / 1e3:.0f} km): {n['run_energy_low'] / KWH:.0f}〜{n['run_energy_high'] / KWH:.0f} kWh")


if __name__ == "__main__":
    main()
