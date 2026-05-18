import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from run_case import run_case
from plot_time_space import plot_time_space

DEMANDS = [0, 300, 600, 900, 1200]
LABELS  = ["0 veh/h", "300 veh/h", "600 veh/h", "900 veh/h", "1200 veh/h"]

LANE1_CASES = [
    {"config": f"cases/t3_lane_1_demand_{d}/sim.sumocfg",
     "output": f"results/t3_lane1_ev_demand_{d}.csv"}
    for d in DEMANDS
]
LANE2_CASES = [
    {"config": f"cases/t3_lane_2_demand_{d}/sim.sumocfg",
     "output": f"results/t3_lane2_ev_demand_{d}.csv"}
    for d in DEMANDS
]

PLOT_KWARGS = dict(
    intersection_x=-250.0,
    ai_decoding_time=0.75,
    camera_coverage_time=1.05,
    ev_free_speed=29.0,
    align_at_intersection=True,
)

if __name__ == "__main__":
    print("=== T-intersection single-lane ===")
    for case in LANE1_CASES:
        print(f"  {case['config']}")
        run_case(config_file=case["config"], ev_id="EV_0",
                 route_length=500.0, output_csv=case["output"])

    print("\n=== T-intersection double-lane ===")
    for case in LANE2_CASES:
        print(f"  {case['config']}")
        run_case(config_file=case["config"], ev_id="EV_0",
                 route_length=500.0, output_csv=case["output"])

    print("\n=== Plotting ===")
    plot_time_space(
        input_csvs=[c["output"] for c in LANE1_CASES],
        labels=LABELS,
        output_png="figures/t3_comparison_lane1.png",
        title="T-Intersection Single-Lane — EV Time-Space (0–1200 veh/h)",
        **PLOT_KWARGS,
    )
    plot_time_space(
        input_csvs=[c["output"] for c in LANE2_CASES],
        labels=LABELS,
        output_png="figures/t3_comparison_lane2.png",
        title="T-Intersection Double-Lane — EV Time-Space (0–1200 veh/h)",
        **PLOT_KWARGS,
    )
