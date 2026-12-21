import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

# ==========================================
# Project paths
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "outputs"

# ==========================================
# Pollutant configurations
# ==========================================

POLLUTANTS = [
    {
        "name": "PM10",
        "file": "pm10_7day_forecast.csv",
        "output": "pm10_7day_forecast_zoomed.png",
        "color": "red",
    },
    {
        "name": "Ozone (O3)",
        "file": "o3_7day_forecast.csv",
        "output": "ozone_7day_forecast_zoomed.png",
        "color": "darkorange",
    },
    {
        "name": "PM2.5",
        "file": "pm25_7day_forecast.csv",
        "output": "pm25_7day_forecast_zoomed.png",
        "color": "royalblue",
    },
]

# ==========================================
# Plot function
# ==========================================

def plot_zoomed_forecast(config):

    csv_path = OUTPUT_DIR / config["file"]
    print(f"\n正在处理：{config['name']}")
    print(f"CSV 路径：{csv_path}")
    print(f"文件是否存在：{csv_path.exists()}")

    if not csv_path.exists():
        print(f"File not found: {csv_path}")
        return

    # Read forecast CSV
    df = pd.read_csv(csv_path)
    print(f"CSV 列名：{df.columns.tolist()}")
    print(f"CSV 数据行数：{len(df)}")

    print(f"\nProcessing {config['name']}")
    print("CSV columns:", df.columns.tolist())

    # Identify columns
    date_col = next(
        col for col in df.columns
        if "date" in col.lower()
    )

    forecast_col = next(
        col for col in df.columns
        if "forecast" in col.lower()
        or "predict" in col.lower()
    )

    # Prepare data
    df[date_col] = pd.to_datetime(
        df[date_col],
        errors="coerce"
    )

    df[forecast_col] = pd.to_numeric(
        df[forecast_col],
        errors="coerce"
    )

    df = df.dropna(
        subset=[date_col, forecast_col]
    ).sort_values(date_col)

    if df.empty:
        print("No valid forecast data.")
        return

    # ======================================
    # Create figure
    # ======================================

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.plot(
        df[date_col],
        df[forecast_col],
        color=config["color"],
        marker="o",
        linewidth=2.5,
        markersize=7,
        label=f"{config['name']} 7-Day Forecast"
    )

    # Display forecast values
    for date, value in zip(
        df[date_col],
        df[forecast_col]
    ):
        ax.annotate(
            f"{value:.2f}",
            (date, value),
            textcoords="offset points",
            xytext=(0, 12),
            ha="center",
            fontsize=10
        )

    # Titles and labels
    ax.set_title(
        f"Macau {config['name']} - Zoomed 7-Day Forecast",
        fontsize=15
    )

    ax.set_xlabel("Date")
    ax.set_ylabel("Concentration (µg/m³)")

    # Daily date ticks
    ax.xaxis.set_major_locator(
        mdates.DayLocator(interval=1)
    )

    ax.xaxis.set_major_formatter(
        mdates.DateFormatter("%m-%d")
    )

    # Zoom Y-axis
    y_min = df[forecast_col].min()
    y_max = df[forecast_col].max()

    margin = max(
        (y_max - y_min) * 0.3,
        1.0
    )

    ax.set_ylim(
        y_min - margin,
        y_max + margin
    )

    ax.grid(
        True,
        linestyle="--",
        alpha=0.4
    )

    ax.legend()

    fig.autofmt_xdate()
    plt.tight_layout()

    # ======================================
    # Save image
    # ======================================

    save_path = OUTPUT_DIR / config["output"]

    plt.savefig(
        save_path,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Saved: {save_path}")


# ==========================================
# Main program
# ==========================================

if __name__ == "__main__":

    print("Generating zoomed forecast plots...")

    for pollutant in POLLUTANTS:
        try:
            plot_zoomed_forecast(pollutant)

        except Exception as e:
            print(
                f"Error processing "
                f"{pollutant['name']}: {e}"
            )

    print("\nAll plotting tasks finished!")
