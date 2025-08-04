import requests
import pandas as pd

# 设置请求的参数
latitude = 52.52
longitude = 13.41
hourly_params = "temperature_2m,relative_humidity_2m,dew_point_2m,precipitation,rain,cloud_cover"
daily_params = "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_sum,rain_sum,snowfall_sum,wind_speed_10m_max,"
start_hourly_date = "2025-07-01T00:00"
end_hourly_date = "2025-07-01T23:00"
start_daily_date = "2024-01-01"
end_daily_date = "2025-07-01"

# 获取小时数据
hourly_url = f"https://archive-api.open-meteo.com/v1/archive?latitude={latitude}&longitude={longitude}&start_date={start_hourly_date[:10]}&end_date={end_hourly_date[:10]}&hourly={hourly_params}"
hourly_response = requests.get(hourly_url)
hourly_data = hourly_response.json()

# 转换为 DataFrame 并保存为 CSV
hourly_df = pd.DataFrame(hourly_data['hourly'])
hourly_df.to_csv('hourly_weather_data.csv', index=False)
print("Hourly Data (first 10 rows):")
print(hourly_df.head(10))

# 获取每日数据
daily_url = f"https://archive-api.open-meteo.com/v1/archive?latitude={latitude}&longitude={longitude}&start_date={start_daily_date}&end_date={end_daily_date}&daily={daily_params}&timezone=GMT"
daily_response = requests.get(daily_url)
daily_data = daily_response.json()

# 转换为 DataFrame 并保存为 CSV
daily_df = pd.DataFrame(daily_data['daily'])
daily_df.to_csv('daily_weather_data.csv', index=False)
print("\nDaily Data (first 30 days):")
print(daily_df.head(30))