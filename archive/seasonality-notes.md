# Annual seasonality experiment

Original working notes from the first semester. These fragments compare elapsed days with the calendar day of year and include data-scaled priors. They assume a notebook session with variables already defined. The runnable scripts in [models](../models/) use the day of year and fixed prior scales.

```python
# # Calculate estimated seasonal component
seasonal_component = (
    sin_samples.mean() * season_sin
    + cos_samples.mean() * season_cos
)

plt.figure(figsize=(14, 5))

plt.plot(
    df["date"],
    seasonal_component,
    color="purple",
    linewidth=1.5,
    label="Estimated Annual Seasonal Component"
)

plt.axhline(
    y=0,
    color="gray",
    linestyle="--",
    alpha=0.7
)

plt.title(
    "PM10 Annual Seasonal Component",
    fontsize=14
)

plt.xlabel("Date")
plt.ylabel("Seasonal Contribution")

plt.legend()
plt.grid(alpha=0.25)
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "pm10_seasonal_component.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

# Create time variables
start_date = df["date"].min()

# Time trend in years
df["time_years"] = (
    (df["date"] - start_date).dt.total_seconds()
    / (365.25 * 24 * 60 * 60)
)

# Time elapsed in days
df["time_days"] = (
    (df["date"] - start_date).dt.total_seconds()
    / (24 * 60 * 60)
)

x = df["time_years"].values
t_days = df["time_days"].values

# Annual seasonal components
df["season_sin"] = np.sin(
    2 * np.pi * t_days / 365.25
)

df["season_cos"] = np.cos(
    2 * np.pi * t_days / 365.25
)

season_sin = df["season_sin"].values
season_cos = df["season_cos"].values


# change with pm.models part
# Seasonal coefficients
seasonal_scale = max(float(np.std(y)), 1.0)

season_sin_coef = pm.Normal(
    "season_sin_coef",
    mu=0,
    sigma=seasonal_scale
)

season_cos_coef = pm.Normal(
    "season_cos_coef",
    mu=0,
    sigma=seasonal_scale
)

# Linear trend + annual seasonal components
mu = (
    intercept
    + slope * x
    + season_sin_coef * season_sin
    + season_cos_coef * season_cos
)


#...
#Change posterior summary of each model, add two instances(in summary_pm10 and trace_pm10)
summary_pm10 = az.summary(
    trace_pm10,
    var_names=[
        "intercept",
        "slope",
        "season_sin_coef",
        "season_cos_coef",
        "sigma"
    ]
)


#
# Change the future 7-day prediction parts
# Generate future time variables
future_t_days = (
    (future_dates - start_date).total_seconds()
    / (24 * 60 * 60)
).to_numpy()

future_x = future_t_days / 365.25

# Generate future seasonal components
future_season_sin = np.sin(
    2 * np.pi * future_t_days / 365.25
)

future_season_cos = np.cos(
    2 * np.pi * future_t_days / 365.25
)

# Extract posterior samples
intercept_samples = (
    trace_pm10.posterior["intercept"].values.flatten()
)

slope_samples = (
    trace_pm10.posterior["slope"].values.flatten()
)

sin_samples = (
    trace_pm10.posterior["season_sin_coef"].values.flatten()
)

cos_samples = (
    trace_pm10.posterior["season_cos_coef"].values.flatten()
)

# Calculate seasonal predictions
future_prediction_samples = (
    intercept_samples[:, None]
    + slope_samples[:, None] * future_x[None, :]
    + sin_samples[:, None] * future_season_sin[None, :]
    + cos_samples[:, None] * future_season_cos[None, :]
)

# Single forecast line: posterior mean
predicted_mean = future_prediction_samples.mean(axis=0)


#
# Change the historical_fitted line
historical_fitted = (
    intercept_samples.mean()
    + slope_samples.mean() * x
    + sin_samples.mean() * season_sin
    + cos_samples.mean() * season_cos
)


#
# add a seasonal analyze graph
# Calculate estimated seasonal component
seasonal_component = (
    sin_samples.mean() * season_sin
    + cos_samples.mean() * season_cos
)

plt.figure(figsize=(14, 5))

plt.plot(
    df["date"],
    seasonal_component,
    color="purple",
    linewidth=1.5,
    label="Estimated Annual Seasonal Component"
)

plt.axhline(
    y=0,
    color="gray",
    linestyle="--",
    alpha=0.7
)

plt.title(
    "PM10 Annual Seasonal Component",
    fontsize=14
)

plt.xlabel("Date")
plt.ylabel("Seasonal Contribution")

plt.legend()
plt.grid(alpha=0.25)
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "pm10_seasonal_component.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

```
