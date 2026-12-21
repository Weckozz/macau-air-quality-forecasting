import pandas as pd
import numpy as np
import pymc as pm
import arviz as az
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pathlib import Path


# ============================================================
# 1. Project paths
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_DIR / "data" / "macau_air_quality_daily.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. Load and clean O3 data
# ============================================================

print("Loading O3 dataset...")

# Skip the first row because it contains export information
df = pd.read_csv(DATA_PATH, skiprows=1)

# Keep required columns
df = df[["date", "pm10", "o3"]].copy()

# Convert data types
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["pm10"] = pd.to_numeric(df["pm10"], errors="coerce")
df["o3"] = pd.to_numeric(df["o3"], errors="coerce")

# Remove missing O3 observations
df = df.dropna(subset=["date", "o3"])

# Sort data by date
df = df.sort_values("date").reset_index(drop=True)

# Create time variable in years
start_date = df["date"].min()

df["time_years"] = (
    (df["date"] - start_date).dt.total_seconds()
    / (365.25 * 24 * 60 * 60)
)

# Annual seasonality (Sine + Cosine)
day_of_year = df["date"].dt.day_of_year.to_numpy()

sin_year = np.sin(2 * np.pi * (day_of_year - 1) / 365.25)
cos_year = np.cos(2 * np.pi * (day_of_year - 1) / 365.25)

# Define independent and dependent variables
x = df["time_years"].values
y = df["o3"].values

print("\nO3 data cleaning completed!")
print("Number of observations:", len(df))
print("Start date:", df["date"].min())
print("End date:", df["date"].max())


# ============================================================
# 3. Build Bayesian Linear Regression Model
# ============================================================

print("\nBuilding O3 Bayesian regression model...")

with pm.Model() as model_o3:

    # Prior distributions
    intercept = pm.Normal(
        "intercept",
        mu=30,
        sigma=20
    )

    slope = pm.Normal(
        "slope",
        mu=0,
        sigma=10
    )

    sigma = pm.HalfNormal(
        "sigma",
        sigma=30
    )

    # Linear regression equation
    season_sin = pm.Normal("season_sin", mu=0, sigma=20)
    season_cos = pm.Normal("season_cos", mu=0, sigma=20)

    mu = (
        intercept
        + slope * x
        + season_sin * sin_year
        + season_cos * cos_year
    )

    # Likelihood
    pm.Normal(
        "o3_obs",
        mu=mu,
        sigma=sigma,
        observed=y
    )


# ============================================================
# 4. MCMC Sampling
# ============================================================

print("\nStarting O3 MCMC sampling...")

with model_o3:

    trace_o3 = pm.sample(
        draws=1000,
        tune=500,
        chains=2,
        cores=1,
        target_accept=0.95,
        random_seed=42,
        return_inferencedata=True
    )

print("\nO3 MCMC sampling completed!")


# ============================================================
# 5. Posterior Summary
# ============================================================

print("\nO3 Posterior Summary:")

summary_o3 = az.summary(
    trace_o3,
    var_names=["intercept", "slope", "season_sin", "season_cos", "sigma"]
)

print(summary_o3)

# Save posterior summary
summary_o3.to_csv(
    OUTPUT_DIR / "o3_posterior_summary.csv"
)


# ============================================================
# 6. Posterior Distribution Plot
# ============================================================

print("\nGenerating O3 posterior distribution plot...")

az.plot_posterior(
    trace_o3,
    var_names=["intercept", "slope", "season_sin", "season_cos", "sigma"]
)

plt.suptitle(
    "O3 Posterior Distributions",
    y=1.02
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "o3_posterior.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 7. Trace Plot
# ============================================================

print("\nGenerating O3 trace plot...")

az.plot_trace(
    trace_o3,
    var_names=["intercept", "slope", "season_sin", "season_cos", "sigma"]
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "o3_trace_plot.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 8. Forecast O3 for the Next 7 Days
# ============================================================

print("\nGenerating 7-day O3 forecast...")

forecast_days = 7

# Generate the next 7 dates
last_date = df["date"].max()

future_dates = pd.date_range(
    start=last_date + pd.Timedelta(days=1),
    periods=forecast_days,
    freq="D"
)

future_day_of_year = future_dates.day_of_year.to_numpy()

future_sin = np.sin(
    2 * np.pi * (future_day_of_year - 1) / 365.25
)

future_cos = np.cos(
    2 * np.pi * (future_day_of_year - 1) / 365.25
)

# Convert future dates into the same time scale
future_x = (
    (future_dates - start_date).total_seconds()
    / (365.25 * 24 * 60 * 60)
).to_numpy()

# Extract posterior samples
intercept_samples = (
    trace_o3.posterior["intercept"].values.flatten()
)

slope_samples = (
    trace_o3.posterior["slope"].values.flatten()
)

season_sin_samples = (
    trace_o3.posterior["season_sin"].values.flatten()
)

season_cos_samples = (
    trace_o3.posterior["season_cos"].values.flatten()
)

# Calculate expected O3 values for each future day
future_prediction_samples = (
    intercept_samples[:, None]
    + slope_samples[:, None] * future_x[None, :]
    + season_sin_samples[:, None] * future_sin[None, :]
    + season_cos_samples[:, None] * future_cos[None, :]
)

# Use posterior mean as the single forecast line
predicted_mean = future_prediction_samples.mean(axis=0)

# Create forecast dataframe
forecast_df = pd.DataFrame({
    "date": future_dates,
    "predicted_o3": predicted_mean
})

print("\nO3 Forecast for the Next 7 Days:")
print(forecast_df.to_string(index=False))

# Save forecast results
forecast_df.to_csv(
    OUTPUT_DIR / "o3_7day_forecast.csv",
    index=False
)


# ============================================================
# 9. Plot Historical Data and 7-Day Forecast
# ============================================================

print("\nGenerating O3 forecast plot...")

# Historical fitted values based on posterior mean
historical_fitted = (
    intercept_samples.mean()
    + slope_samples.mean() * x
    + season_sin_samples.mean() * sin_year
    + season_cos_samples.mean() * cos_year
)

# Connect the fitted trend to the 7-day forecast
forecast_line_dates = pd.DatetimeIndex(
    [last_date]
).append(future_dates)

forecast_line_values = np.concatenate([
    [historical_fitted[-1]],
    predicted_mean
])

plt.figure(figsize=(14, 6))

# Historical O3 observations
plt.plot(
    df["date"],
    df["o3"],
    label="Historical O3",
    color="steelblue",
    linewidth=1.2,
    alpha=0.75
)

# Historical model trend
plt.plot(
    df["date"],
    historical_fitted,
    label="Model Fitted Trend",
    color="green",
    linewidth=2
)

# Future 7-day forecast
plt.plot(
    forecast_line_dates,
    forecast_line_values,
    label="7-Day O3 Forecast",
    color="red",
    linestyle="--",
    marker="o",
    linewidth=2.5,
    markersize=5
)

# Display approximate predicted values
for date, value in zip(future_dates, predicted_mean):

    plt.annotate(
        f"{value:.1f}",
        (date, value),
        textcoords="offset points",
        xytext=(0, 9),
        ha="center",
        fontsize=8
    )

plt.axvline(
    x=last_date,
    color="gray",
    linestyle=":",
    alpha=0.7,
    label="Forecast Start"
)

plt.title(
    "Macau O3: Historical Trend and 7-Day Forecast",
    fontsize=14
)

plt.xlabel("Date")
plt.ylabel("O3 Concentration (µg/m³)")

plt.legend()
plt.grid(alpha=0.25)
plt.xticks(rotation=30)

plt.tight_layout()

# Save forecast figure
plt.savefig(
    OUTPUT_DIR / "o3_7day_forecast.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 10. Finish
# ============================================================

print("\n========================================")
print("O3 Bayesian Forecasting Completed!")
print("========================================")

print("Generated files:")
print("- o3_posterior_summary.csv")
print("- o3_posterior.png")
print("- o3_trace_plot.png")
print("- o3_7day_forecast.csv")
print("- o3_7day_forecast.png")
