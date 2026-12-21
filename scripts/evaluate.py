"""Score the archived forecasts or a new run against the same September week."""

import argparse
import csv
import math
import statistics
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results" / "november-2026"
POLLUTANTS = {"pm10": "PM₁₀", "pm25": "PM₂.₅", "o3": "O₃"}
WEEK = tuple(date(2026, 9, 1) + timedelta(days=i) for i in range(7))


def series(path, column):
    """Reject duplicate or misaligned dates instead of silently dropping pairs."""
    data = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            day = date.fromisoformat(row["date"])
            value = float(row[column])
            if day in data or not math.isfinite(value):
                raise ValueError(f"Duplicate date or nonfinite value: {path}, {day}")
            data[day] = value
    if sorted(data) != list(WEEK):
        raise ValueError(f"{path} must cover exactly September 1–7, 2026")
    return [data[day] for day in WEEK]


def metrics(observed, predicted):
    if not observed or len(observed) != len(predicted):
        raise ValueError("Expected one forecast per observation")
    errors = [abs(y - yhat) for y, yhat in zip(observed, predicted)]
    mae = statistics.mean(errors)
    rmse = math.sqrt(statistics.mean(e * e for e in errors))
    # MAPE is undefined if any denominator is zero.
    mape = None if 0 in observed else 100 * statistics.mean(
        error / abs(y) for error, y in zip(errors, observed)
    )
    return mae, rmse, mape


def load(directory):
    return {
        key: (
            series(ARCHIVE / "observations.csv", key),
            series(directory / f"{key}_7day_forecast.csv", f"predicted_{key}"),
        )
        for key in POLLUTANTS
    }


def plot(pairs, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    fig, axes = plt.subplots(1, 3, figsize=(12, 4.1))
    fig.subplots_adjust(left=.055, right=.98, bottom=.19, top=.75, wspace=.27)
    ink, teal, rust = "#17324a", "#00796d", "#c4491b"
    days = list(range(1, 8))
    for ax, (key, (obs, pred)) in zip(axes, pairs.items()):
        ax.set_title(POLLUTANTS[key], loc="left", fontsize=14, weight="bold", color=ink, pad=10)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dee6eb", linewidth=.8)
        ax.spines[:].set_visible(False)
        ax.plot(days, obs, color=teal, marker="o", linewidth=2.6, markersize=5, label="Observed")
        ax.plot(days, pred, color=rust, marker="s", linewidth=2.2, markersize=4,
                linestyle="--", label="Forecast")
        ax.set_xticks(days)
        ax.set_xlim(.8, 7.2)
        ax.set_ylim(0, max(obs + pred) * 1.10)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.tick_params(axis="both", length=0, pad=6, colors=ink)
    fig.text(.055, .93, "Macau air quality, 1–7 September 2026", fontsize=16, weight="bold", color=ink)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper right",
               bbox_to_anchor=(.986, .985), frameon=False, ncol=2, fontsize=11)
    fig.text(.055, .04, "Day of September  •  Concentration in µg/m³  •  Each panel has its own vertical scale.",
             color="#435b70", fontsize=10)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=170, bbox_inches="tight", pad_inches=.20)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecasts", type=Path, default=ARCHIVE)
    parser.add_argument("--plot", type=Path, help="Optional PNG output, requires Matplotlib")
    args = parser.parse_args()
    pairs = load(args.forecasts)
    print("Pollutant    MAE    RMSE    MAPE")
    for key, (obs, pred) in pairs.items():
        mae, rmse, mape = metrics(obs, pred)
        percent = "n/a" if mape is None else f"{mape:.2f}%"
        print(f"{key:9} {mae:6.2f}  {rmse:6.2f}  {percent:>6}")
    if args.plot:
        plot(pairs, args.plot)


if __name__ == "__main__":
    main()
