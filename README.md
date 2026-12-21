# Forecasting air quality in Macau with PyMC

**Final-year research project · In progress**

How well can a long-term trend and an annual cycle predict the next seven days of air pollution in Macau? I fitted separate Bayesian regressions for PM₁₀, PM₂.₅ and ozone (O₃) and compared their forecasts with observations. I am now testing what additional information the models need to capture daily peaks.

![Observed and forecast concentrations of PM10, PM2.5 and ozone over the first week of September 2026](docs/figures/forecast-week.png)

## What the first forecast missed

In the November progress report, PM₂.₅ rose from 4.5 to 21.4 µg/m³ over the test week. Its archived forecast stayed near 13.5 µg/m³. The other two forecasts also changed slowly while observed concentrations rose and fell. The next question is whether rainfall and recent pollutant levels can reduce these errors across multiple weeks.

| Pollutant | Training observations | MAE (µg/m³) | RMSE (µg/m³) | MAPE |
| --- | ---: | ---: | ---: | ---: |
| PM₁₀ | 1,000 | 6.06 | 7.18 | 31.01% |
| PM₂.₅ | 999 | 4.95 | 5.78 | 58.82% |
| O₃ | 1,000 | 23.56 | 28.88 | 37.73% |

These figures describe **one holdout week, 1–7 September 2026**. They use the [archived November forecasts](results/november-2026/) at full precision and the observations shown in the presentation. Low readings make percentage errors sensitive to individual days. For example, the first day alone contributed about 29 percentage points to PM₂.₅ MAPE.

The PM₂.₅ archive has nearly constant daily increments and no seasonal coefficients in its saved summary. The current script includes seasonality. A [December refit](results/december-2026/) gave lower PM₂.₅ MAE and slightly higher RMSE for the same week. Both versions are preserved. [See the model history and limitations](docs/research-notes.md).

## Reproduce the comparison

Run these commands from the repository root with Python 3.11. The evaluation and six checks use only the standard library and the included CSVs.

```bash
python scripts/evaluate.py
python -m unittest discover -s tests -v
```

To fit the three models in an activated virtual environment, install the pinned dependencies and run the following commands.

```bash
python -m pip install -r requirements.txt
python models/pm10_model.py
python models/pm25_model.py
python models/ozone_model.py
python scripts/evaluate.py --forecasts outputs --plot outputs/refit.png
```

Each fit writes forecasts, parameter summaries, posterior densities and trace plots to `outputs/`. Run `python plot_all_zoom.py` after fitting to inspect the predictions on a narrower scale. Rebuild the comparison at the top of this page with `python scripts/evaluate.py --plot outputs/archive.png`.

## How the models work

The training window spans **6 December 2023 through 31 August 2026**. Each [model](models/) uses a linear trend in elapsed years, a sine and cosine pair for the annual cycle, and a Gaussian observation model. PyMC samples two chains with 500 tuning iterations and 1,000 retained draws per chain. The plotted forecasts are posterior means. [Parameter diagnostics and the modelling assumptions](docs/research-notes.md) describe what these numbers can tell us.

![Macau daily PM10 and daily maximum eight-hour ozone readings over the training window](docs/figures/history.png)

## Weather data and next experiment

The [rainfall collector](scripts/collect_rainfall.py) extracts daily totals from the Taipa Grande station reports. All 1,000 dates match the pollutant exports. Daily sums differ from the official monthly totals in 9 of 33 months by at most 1.2 mm. The [data notes](data/README.md) record these differences and the one missing PM₂.₅ value.

**Rainfall is collected but has not yet entered the fitted models.** The next experiment will compare a persistence forecast, the seasonal model and models with lagged pollution and weather across rolling seven-day windows. Each forecast will use only information available at its issue time.

## Project files

| Path | What it contains |
| --- | --- |
| [data](data/) | Original monitoring exports, daily rainfall, provenance and quality checks |
| [models](models/) | Three pollutant-specific PyMC scripts |
| [scripts](scripts/) | Rainfall extraction and seven-day forecast evaluation |
| [results/november-2026](results/november-2026/) | Archived forecasts, observations, diagnostic tables and figures |
| [results/december-2026](results/december-2026/) | Refit of all three scripts, forecasts, diagnostics and caveats |
| [archive](archive/) | Earlier 90-day PM₁₀ experiment and seasonality notes |
| [tests](tests/) | Reproducible checks of dates, missing observations and scoring |

This repository is a private research archive. Before sharing any dataset externally, review the provider’s terms and institutional requirements. The forecasts are experimental.
