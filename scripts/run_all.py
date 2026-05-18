import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from run_case import run_case
from plot_time_space import plot_time_space

DEMANDS = [0, 300, 600, 900, 1200]
LABELS  = ["0 veh/h", "300 veh/h", "600 veh/h", "900 veh/h", "1200 veh/h"]

LANE1_CASES = [
    {"config": f"cases/lane_1_tl_demand_{d}/sim.sumocfg",
     "output": f"results/lane1_ev_demand_{d}.csv"}
    for d in DEMANDS
]

LANE2_CASES = [
    {"config": f"cases/lane_2_tl_demand_{d}/sim.sumocfg",
     "output": f"results/lane2_ev_demand_{d}.csv"}
    for d in DEMANDS
]

EV_ID          = "EV_0"
ROUTE_LENGTH   = 500.0
INTERSECTION_X = -250.0
PLOT_KWARGS    = dict(
    intersection_x=INTERSECTION_X,
    ai_decoding_time=0.75,
    camera_coverage_time=1.05,
    ev_free_speed=29.0,
    align_at_intersection=True,
)


def run_group(cases):
    for case in cases:
        print(f"  Running: {case['config']}")
        run_case(
            config_file=case["config"],
            ev_id=EV_ID,
            route_length=ROUTE_LENGTH,
            output_csv=case["output"],
        )


if __name__ == "__main__":
    print("=== Single-lane cases ===")
    run_group(LANE1_CASES)

    print("\n=== Double-lane cases ===")
    run_group(LANE2_CASES)

    print("\n=== Plotting single-lane ===")
    plot_time_space(
        input_csvs=[c["output"] for c in LANE1_CASES],
        labels=LABELS,
        output_png="figures/comparison_lane1_all.png",
        title="Single-Lane Intersection — EV Time-Space (0–1200 veh/h)",
        **PLOT_KWARGS,
    )

    print("=== Plotting double-lane ===")
    plot_time_space(
        input_csvs=[c["output"] for c in LANE2_CASES],
        labels=LABELS,
        output_png="figures/comparison_lane2_all.png",
        title="Double-Lane Intersection — EV Time-Space (0–1200 veh/h)",
        **PLOT_KWARGS,
    )
