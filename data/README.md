# Data sources and quality checks

The three input files cover 6 December 2023 through 31 August 2026, inclusive. Join by local calendar date. The pollution exports are newest first and the rain file is oldest first.

| File | Provider and variable | Coverage |
| --- | --- | --- |
| [macau_air_quality_daily.csv](macau_air_quality_daily.csv) | [Macao Environmental Protection Bureau (DSPA)](https://www.dspa.gov.mo/). PM₁₀ daily mean and O₃ daily maximum eight-hour mean, in µg/m³ | 1,000 valid values each |
| [macau_air_quality_pm25.CSV](macau_air_quality_pm25.CSV) | DSPA. PM₂.₅ daily mean, in µg/m³ | 1,000 dates, 999 valid measurements |
| [rainfall.csv](rainfall.csv) | [Macao Meteorological and Geophysical Bureau (SMG)](https://www.dsmg.gov.mo/en). Taipa Grande daily total precipitation, in mm | 1,000 days, 389 wet and 611 dry |

## Pollution exports

Skip the first metadata row. The second row contains field names and a leading empty field. The PM₂.₅ column is named `pm2.5`. On 12 March 2025 the original value is `--`. Only the PM₂.₅ model excludes that observation. The calendar is never compressed. The unusually high PM₁₀ observation of 392.58 µg/m³ on 13 April 2025 remains in the export pending source verification.

The original exports do not identify a particular pollutant station. Taipa Grande provides a single weather series, so the geographic match remains a limitation.

## Rainfall

Data provided by the Meteorological and Geophysical Bureau, Government of the Macao Special Administrative Region. Compiled from the bureau’s daily weather reviews on 20 December 2026. The [14 August 2025 report](https://cms.smg.gov.mo/uploads/sync/pdf/ReviewYesterday/ReviewYesterday_20250814.pdf) records the maximum of 265.4 mm. Daily reviews use automatic observations with limited quality checks. [Fully checked observations can be requested separately](https://www.gov.mo/zh-hant/services/ps-1871/ps-1871a/).

The PDF filename corresponds to the observation day. The issue date is the next day. The collector checks both dates and the station, then reads the total rainfall field. A missing or invalid report stops extraction. No daily value has been adjusted to force a monthly match.

The included CSV is ready to use. To rebuild a separate copy, install the dependencies and run the following from the repository root. The full audit downloads 1,005 daily and 33 monthly public PDFs to a local cache. Run the first command alone for a one-day example.

```bash
python scripts/collect_rainfall.py --start 2025-08-14 --end 2025-08-14 --output outputs/one-day.csv
python scripts/collect_rainfall.py --check-monthly --output outputs/rainfall-check.csv
python scripts/collect_rainfall.py --offline --check-monthly --output outputs/rainfall-offline.csv
```

### Monthly cross-check

The comparison covers complete calendar months. The first five days of December 2023 are used only for this audit. The other 24 monthly totals agree exactly.

| Month and official report | Sum of daily reports (mm) | Monthly report (mm) | Daily sum minus report (mm) |
| --- | ---: | ---: | ---: |
| [2023-12](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202312.pdf) | 3.4 | 3.2 | +0.2 |
| [2024-01](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202401.pdf) | 8.2 | 8.0 | +0.2 |
| [2024-03](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202403.pdf) | 33.6 | 33.4 | +0.2 |
| [2025-02](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202502.pdf) | 9.4 | 9.8 | -0.4 |
| [2025-10](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202510.pdf) | 75.4 | 75.6 | -0.2 |
| [2026-01](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202601.pdf) | 5.0 | 4.6 | +0.4 |
| [2026-04](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202604.pdf) | 137.0 | 136.8 | +0.2 |
| [2026-06](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202606.pdf) | 369.2 | 369.0 | +0.2 |
| [2026-07](https://cms.smg.gov.mo/uploads/sync/pdf/CLI/CLI_Month_report/c_resumo_202607.pdf) | 963.2 | 962.0 | +1.2 |

## Holdout observations

The [seven observed values per pollutant](../results/november-2026/observations.csv) were transcribed at the precision shown on slide 11 of the 19 November 2026 progress presentation. The presentation credits DSPA. The corresponding dates come from the forecast files. These 21 measurements are used only in evaluation.
