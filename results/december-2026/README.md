# December 2026 reproducibility check

All three [current scripts](../../models/) were run on the original training data. This refit uses the same 1–7 September observations as the [November comparison](../november-2026/). It adds no weather variables and provides no independent test week.

| Pollutant | MAE (µg/m³) | RMSE (µg/m³) | MAPE | Files |
| --- | ---: | ---: | ---: | --- |
| PM₁₀ | 6.06 | 7.18 | 31.00% | [Forecast](pm10_7day_forecast.csv) · [Parameters](pm10_posterior_summary.csv) |
| PM₂.₅ | 4.57 | 5.84 | 40.87% | [Forecast](pm25_7day_forecast.csv) · [Parameters](pm25_posterior_summary.csv) |
| O₃ | 23.56 | 28.88 | 37.73% | [Forecast](o3_7day_forecast.csv) · [Parameters](o3_posterior_summary.csv) |

From the repository root, run `python scripts/evaluate.py --forecasts results/december-2026` to recompute these scores.

PM₂.₅ is the main difference. Its mean absolute error fell from 4.95 to 4.57 µg/m³, while its root mean squared error rose from 5.78 to 5.84 µg/m³. The current fit includes annual sine and cosine terms. The code revision behind the old forecast is uncertain. One week cannot resolve which approach generalises better.

## Run notes

The check used Python 3.11.9 on Windows, PyMC 5.28.5 and PyTensor in NUMBA mode with Numba 0.65.1. Each model used two chains, 500 tuning steps and 1,000 retained draws per chain. The scripts set the seed to 42. Numerical backends can produce slightly different samples.

The ozone sampler emitted an `overflow encountered in dot` warning during the run. Sampling completed and all 15 parameter summaries report R-hat of 1.00 at the displayed precision. This does not rule out numerical problems. Review sampler diagnostics and test the ozone fit with additional chains before using it for inference.
