# Model development and evaluation

## First semester

The [early PM₁₀ experiment](../archive/pm10_trend_only.py) fitted a linear trend and simulated a 90-day predictive distribution. It included observation noise. The [working notes](../archive/seasonality-notes.md) record a later approach to annual variation.

The current scripts fit PM₁₀, PM₂.₅ and O₃ separately. With elapsed time $t$ in years and calendar day $d$, the conditional mean is

$$
\mu(t,d)=\alpha + \beta t + a\sin(2\pi(d-1)/365.25) + b\cos(2\pi(d-1)/365.25).
$$

The observation model is Gaussian with standard deviation $\sigma$. The intercept has a Normal prior with mean 30 and standard deviation 20. The trend and annual coefficients have zero-centred Normal priors with standard deviations 10 and 20 respectively. The residual scale has a Half-Normal prior with scale 30. Each model uses the same prior settings, which merits review because ozone concentrations have a different scale.

Each seven-day prediction averages draws of the conditional mean. It does not include future observation noise. The Gaussian model can assign probability to negative concentrations, especially at low levels. A future predictive check should quantify how often this occurs.

## Interpreting the November results

The [archived outputs](../results/november-2026/) preserve the forecast means at full precision. The observations were read from the three figures in the November presentation. Percentage errors can differ slightly from the slides because the displayed forecasts were rounded.

The archived PM₂.₅ predictions decline by nearly the same amount every day. Its summary reports an intercept, a slope and a residual scale. The saved files do not establish which model revision generated those values. The current PM₂.₅ file includes sine and cosine terms. Its output should be scored separately from the archived run.

### Example diagnostics for PM₁₀

![November PM10 posterior distributions for intercept, slope and noise scale](figures/pm10_posterior.png)

The PM₁₀ slope has a posterior mean of −2.456 µg/m³ per year and a 94% highest density interval of −4.131 to −0.831 under this specification. The interval describes a trend parameter. It does not measure seven-day forecast uncertainty.

![November PM10 traces and marginal distributions](figures/pm10_trace_plot.png)

The archived [PM₁₀ summary](../results/november-2026/pm10_posterior_summary.csv) reports R-hat values of 1.00–1.01 for these three variables. The archived plots omit the seasonal terms. New runs output diagnostics for all five parameters. Convergence checks and forecast accuracy answer different questions.

## December data collection

The rainfall series covers the same dates as the pollution exports. It is deliberately separate from the seven-day forecast inputs. For example, an observation recorded on 2 September would be unavailable when issuing a forecast on 31 August. Even a one-day lag can leak information into later days of a multi-day forecast.

The planned comparison uses the same chronological training cutoffs for all models. A persistence forecast carries the last available concentration through the full week. Each new weather feature should come from a measurement available by the cutoff or a weather forecast issued by that time. Results using actual future weather would be labelled as retrospective analysis.

## Archive preparation

The project copy removes an accidentally pasted shell command from the ozone script, saves plots without opening interactive windows and includes seasonal coefficients in the diagnostics. The model equations and prior settings are preserved. The archived forecast CSVs and diagnostic images are unchanged. AI assistance was used for rainfall extraction, packaging, validation and the consolidated comparison graphic.
