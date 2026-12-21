from pathlib import Path

import pandas as pd
import numpy as np
import pymc as pm
import arviz as az
import matplotlib.pyplot as plt


# ========================================
# 0. 设置项目路径
# ========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_DIR / "data" / "macau_air_quality_daily.csv"
OUTPUT_DIR = PROJECT_DIR / "outputs" / "trend_only"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ========================================
# 1. 读取及清洗数据
# ========================================

df = pd.read_csv(DATA_PATH, skiprows=1)

df = df[['date', 'pm10', 'o3']].copy()

df['date'] = pd.to_datetime(df['date'], errors='coerce')
df['pm10'] = pd.to_numeric(df['pm10'], errors='coerce')
df['o3'] = pd.to_numeric(df['o3'], errors='coerce')

df = df.dropna(subset=['date', 'pm10'])
df = df.sort_values('date').reset_index(drop=True)

print("PM10 数据清洗完成！")
print("数据行数：", len(df))
print("日期范围：", df['date'].min(), "至", df['date'].max())
print(df.head())
print(df.dtypes)


# ========================================
# 2. 构造时间变量
# ========================================

start_date = df['date'].min()

df['time_years'] = (
    (df['date'] - start_date).dt.total_seconds()
    / (365.25 * 24 * 60 * 60)
)

x = df['time_years'].to_numpy()
y = df['pm10'].to_numpy()


# ========================================
# 3. 建立贝叶斯线性回归模型
# ========================================

with pm.Model() as model_pm10:

    intercept = pm.Normal('intercept', mu=30, sigma=20)
    slope = pm.Normal('slope', mu=0, sigma=10)
    sigma = pm.HalfNormal('sigma', sigma=30)

    mu = intercept + slope * x

    pm.Normal(
        'pm10_obs',
        mu=mu,
        sigma=sigma,
        observed=y
    )

    trace_pm10 = pm.sample(
    draws=2000,
    tune=1000,
    chains=2,
    cores=1,
    target_accept=0.95,
    random_seed=42
)


# ========================================
# 4. 输出后验统计结果
# ========================================

summary_pm10 = az.summary(
    trace_pm10,
    var_names=['intercept', 'slope', 'sigma'],
    hdi_prob=0.95,
    round_to=3
)

print("\nPM10 后验统计结果：")
print(summary_pm10)

summary_pm10.to_csv(OUTPUT_DIR / "pm10_summary.csv")


# 保存 Trace Plot
az.plot_trace(trace_pm10, var_names=['intercept', 'slope', 'sigma'])
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "pm10_trace_plot.png", dpi=300)
plt.close()


# ========================================
# 5. 生成未来90天的日期
# ========================================

forecast_days = 90

last_date = df['date'].max()

future_dates = pd.date_range(
    start=last_date + pd.Timedelta(days=1),
    periods=forecast_days,
    freq='D'
)

future_x = (
    (future_dates - start_date).total_seconds()
    / (365.25 * 24 * 60 * 60)
).to_numpy()


# ========================================
# 6. 提取后验样本
# ========================================

posterior = trace_pm10.posterior

intercept_samples = posterior['intercept'].values.reshape(-1)
slope_samples = posterior['slope'].values.reshape(-1)
sigma_samples = posterior['sigma'].values.reshape(-1)


# ========================================
# 7. 计算未来期望浓度
# ========================================

mu_future = (
    intercept_samples[:, None]
    + slope_samples[:, None] * future_x[None, :]
)


# ========================================
# 8. 生成未来实际观测值预测样本
# ========================================

rng = np.random.default_rng(42)

y_future_samples = rng.normal(
    loc=mu_future,
    scale=sigma_samples[:, None]
)


# ========================================
# 9. 汇总预测结果
# ========================================

prediction_df = pd.DataFrame({
    'date': future_dates,
    'predicted_mean': y_future_samples.mean(axis=0),
    'predicted_median': np.median(y_future_samples, axis=0),
    'lower_95_PI': np.quantile(y_future_samples, 0.025, axis=0),
    'upper_95_PI': np.quantile(y_future_samples, 0.975, axis=0)
})

print("\n未来 PM10 概率预测结果：")
print(prediction_df.round(2).to_string(index=False))

prediction_df.to_csv(
    OUTPUT_DIR / "pm10_probabilistic_forecast.csv",
    index=False
)


# ========================================
# 10. 绘制预测图
# ========================================

plt.figure(figsize=(14, 6))

plt.plot(
    df['date'],
    df['pm10'],
    label='Historical PM10',
    alpha=0.6
)

plt.plot(
    prediction_df['date'],
    prediction_df['predicted_mean'],
    label='Predicted Mean',
    linestyle='--'
)

plt.fill_between(
    prediction_df['date'],
    prediction_df['lower_95_PI'],
    prediction_df['upper_95_PI'],
    alpha=0.2,
    label='95% Prediction Interval'
)

plt.axvline(
    last_date,
    linestyle=':',
    label='Forecast Start'
)

plt.title('Macau PM10: Probabilistic Forecast')
plt.xlabel('Date')
plt.ylabel('PM10 Concentration')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "pm10_forecast.png",
    dpi=300
)


plt.close()

print("\nPM10 模型运行完成！")
print("预测结果和图表已保存到 outputs 文件夹。")
