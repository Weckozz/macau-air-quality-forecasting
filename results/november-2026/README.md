# November 2026 forecast archive

The model inputs end on 31 August 2026. The seven daily forecasts and [observed concentrations](observations.csv) cover 1–7 September. These are the files behind the first-semester results. Re-running the models writes to the separate `outputs/` directory.

| Pollutant | Forecast and observations | Forecast mean | Parameter summary | Posterior plots | Trace plots |
| --- | --- | --- | --- | --- | --- |
| PM₁₀ | [Comparison](pm10_comparison.png) | [CSV](pm10_7day_forecast.csv) | [CSV](pm10_posterior_summary.csv) | [Density](../../docs/figures/pm10_posterior.png) | [Chains](../../docs/figures/pm10_trace_plot.png) |
| PM₂.₅ | [Comparison](pm25_comparison.png) | [CSV](pm25_7day_forecast.csv) | [CSV](pm25_posterior_summary.csv) | [Density](pm25_posterior.png) | [Chains](pm25_trace_plot.png) |
| O₃ | [Comparison](o3_comparison.png) | [CSV](o3_7day_forecast.csv) | [CSV](o3_posterior_summary.csv) | [Density](o3_posterior.png) | [Chains](o3_trace_plot.png) |

The zoomed plots show only the forecast and have independent vertical scales. Use the comparison graphs above for forecast errors, or run `python scripts/evaluate.py` from the repository root. See [research notes](../../docs/research-notes.md) for differences between the archived PM₂.₅ output and the current model.
