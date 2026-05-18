import os
import sys
import argparse
import pandas as pd

if "SUMO_HOME" in os.environ:
    tools = os.path.join(os.environ["SUMO_HOME"], "tools")
    sys.path.append(tools)

import traci


def run_case(config_file, ev_id, route_length, output_csv, gui=False):
    sumo_binary = "sumo-gui" if gui else "sumo"

    traci.start([
        sumo_binary,
        "-c", config_file,
        "--start",
        "--quit-on-end"
    ])

    records = []
    ev_departed = False

    while traci.simulation.getMinExpectedNumber() > 0:
        traci.simulationStep()
        t = traci.simulation.getTime()

        if ev_id in traci.vehicle.getIDList():
            ev_departed = True
            distance = traci.vehicle.getDistance(ev_id)
            speed = traci.vehicle.getSpeed(ev_id)
            lane_id = traci.vehicle.getLaneID(ev_id)
            lane_index = traci.vehicle.getLaneIndex(ev_id)
            road_id = traci.vehicle.getRoadID(ev_id)

            # x=0 at destination, x<0 upstream
            x = distance - route_length

            records.append({
                "time": t,
                "x": x,
                "distance": distance,
                "speed": speed,
                "lane_id": lane_id,
                "lane_index": lane_index,
                "road_id": road_id
            })
        elif ev_departed:
            break

    traci.close()

    df = pd.DataFrame(records)
    out_dir = os.path.dirname(output_csv)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    df.to_csv(output_csv, index=False)

    if len(df) > 0:
        last = df.iloc[-1]
        # EV exits network mid-step; extrapolate from last recorded position
        remaining = abs(last["x"]) if last["x"] < 0 else 0
        extra = remaining / last["speed"] if last["speed"] > 0 else 0
        arrival_time = last["time"] + extra
        travel_time = arrival_time - df["time"].min()
        print(f"Saved: {output_csv}")
        print(f"EV depart time:  {df['time'].min():.1f} s")
        print(f"EV arrival time: {arrival_time:.1f} s")
        print(f"EV travel time:  {travel_time:.1f} s")
        print(f"EV speed range:  {df['speed'].min():.2f} ~ {df['speed'].max():.2f} m/s")
    else:
        print("No EV records found. Check EV id, route, and depart time.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--ev-id", default="EV_0")
    parser.add_argument("--edge-length", type=float, default=500.0)
    parser.add_argument("--output", required=True)
    parser.add_argument("--gui", action="store_true")
    args = parser.parse_args()

    run_case(
        config_file=args.config,
        ev_id=args.ev_id,
        route_length=args.edge_length,
        output_csv=args.output,
        gui=args.gui,
    )
