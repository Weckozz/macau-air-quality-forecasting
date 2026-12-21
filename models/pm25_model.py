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

DATA_PATH = PROJECT_DIR / "data" / "macau_air_quality_pm25.CSV"
OUTPUT_DIR = PROJECT_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. Load and clean PM2.5 data
# ============================================================

print("Loading PM2.5 dataset...")

# Skip the first row because it contains export information
df = pd.read_csv(DATA_PATH, skiprows=1)

# Keep required columns
df = df[["date", "pm2.5"]].copy()

# Convert data types
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["pm2.5"] = pd.to_numeric(df["pm2.5"], errors="coerce")

# Remove missing observations
df = df.dropna(subset=["date", "pm2.5"])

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
y = df["pm2.5"].values

print("\nPM2.5 data cleaning completed!")
print("Number of observations:", len(df))
print("Start date:", df["date"].min())
print("End date:", df["date"].max())


# ============================================================
# 3. Build Bayesian Linear Regression Model
# ============================================================

print("\nBuilding PM2.5 Bayesian regression model...")

with pm.Model() as model_pm25:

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
        "pm25_obs",
        mu=mu,
        sigma=sigma,
        observed=y
    )


# ============================================================
# 4. MCMC Sampling
# ============================================================

print("\nStarting PM2.5 MCMC sampling...")

with model_pm25:

    trace_pm25 = pm.sample(
        draws=1000,
        tune=500,
        chains=2,
        cores=1,
        target_accept=0.95,
        random_seed=42,
        return_inferencedata=True
    )

print("\nPM2.5 MCMC sampling completed!")


# ============================================================
# 5. Posterior Summary
# ============================================================

print("\nPM2.5 Posterior Summary:")

summary_pm25 = az.summary(
    trace_pm25,
    var_names=["intercept", "slope", "season_sin", "season_cos", "sigma"]
)

print(summary_pm25)

# Save posterior summary
summary_pm25.to_csv(
    OUTPUT_DIR / "pm25_posterior_summary.csv"
)


# ============================================================
# 6. Posterior Distribution Plot
# ============================================================

print("\nGenerating PM2.5 posterior distribution plot...")

az.plot_posterior(
    trace_pm25,
    var_names=["intercept", "slope", "season_sin", "season_cos", "sigma"]
)

plt.suptitle(
    "PM2.5 Posterior Distributions",
    y=1.02
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "pm25_posterior.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 7. Trace Plot
# ============================================================

print("\nGenerating PM2.5 trace plot...")

az.plot_trace(
    trace_pm25,
    var_names=["intercept", "slope", "season_sin", "season_cos", "sigma"]
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "pm25_trace_plot.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 8. Forecast PM2.5 for the Next 7 Days
# ============================================================

print("\nGenerating 7-day PM2.5 forecast...")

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
    trace_pm25.posterior["intercept"].values.flatten()
)

slope_samples = (
    trace_pm25.posterior["slope"].values.flatten()
)

season_sin_samples = (
    trace_pm25.posterior["season_sin"].values.flatten()
)

season_cos_samples = (
    trace_pm25.posterior["season_cos"].values.flatten()
)

# Calculate expected PM2.5 values for each future day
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
    "predicted_pm25": predicted_mean
})

print("\nPM2.5 Forecast for the Next 7 Days:")
print(forecast_df.to_string(index=False))

# Save forecast results
forecast_df.to_csv(
    OUTPUT_DIR / "pm25_7day_forecast.csv",
    index=False
)


# ============================================================
# 9. Plot Historical Data and 7-Day Forecast
# ============================================================

print("\nGenerating PM2.5 forecast plot...")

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

# Historical PM2.5 observations
plt.plot(
    df["date"],
    df["pm2.5"],
    label="Historical PM2.5",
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
    label="7-Day PM2.5 Forecast",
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
    "Macau PM2.5: Historical Trend and 7-Day Forecast",
    fontsize=14
)

plt.xlabel("Date")
plt.ylabel("PM2.5 Concentration (µg/m³)")

plt.legend()
plt.grid(alpha=0.25)
plt.xticks(rotation=30)

plt.tight_layout()

# Save PM2.5 forecast figure separately
plt.savefig(
    OUTPUT_DIR / "pm25_7day_forecast.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 10. Finish
# ============================================================

print("\n========================================")
print("PM2.5 Bayesian Forecasting Completed!")
print("========================================")

print("Generated files:")
print("- pm25_posterior_summary.csv")
print("- pm25_posterior.png")
print("- pm25_trace_plot.png")
print("- pm25_7day_forecast.csv")
print("- pm25_7day_forecast.png")
