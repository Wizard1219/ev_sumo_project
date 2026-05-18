import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


def find_t_intersection(df, x_col="x_shifted"):
    """Interpolate the time when EV crosses x=0 (intersection)."""
    crossed = df[x_col] >= 0
    if not crossed.any():
        return df["time"].iloc[-1]
    idx = crossed.idxmax()
    if idx == 0:
        return df["time"].iloc[0]
    x0, x1 = df[x_col].iloc[idx - 1], df[x_col].iloc[idx]
    t0, t1 = df["time"].iloc[idx - 1], df["time"].iloc[idx]
    return t0 + (0 - x0) / (x1 - x0) * (t1 - t0)


def plot_time_space(input_csvs, labels, output_png, title, intersection_x=None,
                    ai_decoding_time=None, camera_coverage_time=None, ev_free_speed=29.0,
                    align_at_intersection=False):

    fig, ax = plt.subplots(figsize=(10, 5))

    shift = intersection_x if intersection_x is not None else 0

    # --- detection zone bands ---
    legend_patches = []
    ai_dist = cam_dist = cam_far = cv2x_color = None
    if camera_coverage_time is not None and ai_decoding_time is not None:
        ai_dist  = ev_free_speed * ai_decoding_time
        cam_dist = ev_free_speed * camera_coverage_time
        cam_far  = ai_dist + cam_dist   # camera lower boundary = 21.75 + 30.45 = 52.20 m

        cv2x_color = "#ffd9a0"
        cam_color  = "#b8d4e8"
        ai_color   = "#a8d5ba"

        # Camera: starts where AI ends, extends another cam_dist downward
        ax.axhspan(-cam_far, -ai_dist, alpha=0.45, color=cam_color, zorder=1)
        # AI decoding: innermost zone, closest to intersection
        ax.axhspan(-ai_dist, 0, alpha=0.45, color=ai_color, zorder=1)

        ax.axhline(-ai_dist, color="#5a9e7a", linestyle="--", linewidth=0.9, zorder=4)
        ax.axhline(-cam_far, color="#4a7fa0", linestyle="--", linewidth=0.9, zorder=4)

        legend_patches = [
            mpatches.Patch(color=ai_color,   alpha=0.8, label=f"AI decoding range ({ai_decoding_time} s / {ai_dist:.1f} m)"),
            mpatches.Patch(color=cam_color,  alpha=0.8, label=f"Camera coverage ({camera_coverage_time} s / {cam_dist:.1f} m)"),
            mpatches.Patch(color=cv2x_color, alpha=0.8, label="C-V2X range"),
        ]

    # --- intersection line ---
    ax.axhline(0, color="black", linestyle="--", linewidth=1)

    # --- EV trajectories ---
    default_colors = ["#2ca02c", "#98df8a", "#ffbb78", "#ff7f0e", "#d62728"]
    colors = default_colors[:len(input_csvs)]
    for csv_path, label, color in zip(input_csvs, labels, colors):
        df = pd.read_csv(csv_path)
        df["x_shifted"] = df["x"] - shift

        if align_at_intersection:
            t_inter = find_t_intersection(df)
            t_axis = df["time"] - t_inter
        else:
            t_axis = df["time"]

        ax.plot(t_axis, df["x_shifted"], color=color, linewidth=2, label=label, zorder=3)

    # C-V2X: drawn after trajectories so y-limits are set by data, not by this span
    if cam_dist is not None:
        yb, yt = ax.get_ylim()
        ax.axhspan(yb, -cam_far, alpha=0.35, color=cv2x_color, zorder=0)
        ax.set_ylim(yb, yt)

    # --- axis labels ---
    ax.set_xlabel("Time relative to intersection crossing (s)" if align_at_intersection
                  else "Time (s)")
    ax.set_ylabel("Position relative to intersection (m)")
    ax.set_title(title)
    ax.grid(True, alpha=0.3, zorder=1)

    # right-side zone text
    if legend_patches and ai_dist is not None and cam_dist is not None:
        xr = ax.get_xlim()[1]
        yb = ax.get_ylim()[0]
        ax.text(xr, -ai_dist / 2,
                "AI decoding range",
                va="center", ha="right", fontsize=8, color="#2d7a50", style="italic")
        ax.text(xr, -(ai_dist + cam_far) / 2,
                "camera coverage",
                va="center", ha="right", fontsize=8, color="#2a5f80", style="italic")
        cv2x_mid = (-cam_far + min(yb, -cam_far - 20)) / 2
        ax.text(xr, cv2x_mid,
                "C-V2X",
                va="center", ha="right", fontsize=8, color="#b06000", style="italic")

    # legend
    traj_handles = [plt.Line2D([0], [0], color=c, linewidth=2, label=l)
                    for l, c in zip(labels, default_colors[:len(input_csvs)])]
    inter_handle = [plt.Line2D([0], [0], color="black", linestyle="--",
                               linewidth=1, label="intersection")]
    ax.legend(handles=inter_handle + legend_patches + traj_handles,
              loc="upper left", fontsize=8)

    plt.tight_layout()
    out_dir = os.path.dirname(output_png)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    plt.savefig(output_png, dpi=150)
    print(f"Saved: {output_png}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs",   nargs="+", required=True)
    parser.add_argument("--labels",   nargs="+", required=True)
    parser.add_argument("--output",   required=True)
    parser.add_argument("--title",    default="Emergency Vehicle Time-Space Diagram")
    parser.add_argument("--intersection-x",      type=float, default=None)
    parser.add_argument("--ai-decoding-time",    type=float, default=None,
                        help="AI decoding range expressed as time (s), e.g. 0.75")
    parser.add_argument("--camera-coverage-time",type=float, default=None,
                        help="Camera coverage expressed as time (s), e.g. 1.05")
    parser.add_argument("--ev-free-speed",        type=float, default=29.0,
                        help="EV free-flow speed (m/s) for zone distance calculation")
    parser.add_argument("--align-at-intersection", action="store_true",
                        help="Align all trajectories at the moment each EV crosses the intersection")
    args = parser.parse_args()

    if len(args.inputs) != len(args.labels):
        raise ValueError("--inputs and --labels must have the same number of entries")

    plot_time_space(
        input_csvs=args.inputs,
        labels=args.labels,
        output_png=args.output,
        title=args.title,
        intersection_x=args.intersection_x,
        ai_decoding_time=args.ai_decoding_time,
        camera_coverage_time=args.camera_coverage_time,
        ev_free_speed=args.ev_free_speed,
        align_at_intersection=args.align_at_intersection,
    )
