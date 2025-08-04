import openmeteo_requests
from openmeteo_sdk.Variable import Variable
import pandas as pd
import requests_cache
from retry_requests import retry
import os

# 设置 Open-Meteo API 客户端，包含缓存和重试机制
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

# 定义API请求的URL和参数
latitude = 52.52
longitude = 13.41
models = "icon_seamless"#其他模型

# 请求 URL
url = "https://ensemble-api.open-meteo.com/v1/ensemble"
params = {
    "latitude": latitude,
    "longitude": longitude,
    "hourly": "temperature_2m,relative_humidity_2m,dew_point_2m,apparent_temperature",
    "daily": "temperature_2m_max,temperature_2m_mean,temperature_2m_min,precipitation_sum",
    "models": models
}

# 获取气象数据
responses = openmeteo.weather_api(url, params=params)

# 处理第一个位置的响应
response = responses[0]
print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
print(f"Elevation: {response.Elevation()} m asl")
print(f"Timezone: {response.Timezone()} {response.TimezoneAbbreviation()}")
print(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()} s")

# 处理每小时数据
hourly = response.Hourly()
hourly_variables = list(map(lambda i: hourly.Variables(i), range(0, hourly.VariablesLength())))
hourly_temperature_2m = filter(lambda x: x.Variable() == Variable.temperature and x.Altitude() == 2, hourly_variables)

# 构建每小时数据字典
hourly_data = {
    "date": pd.date_range(
        start=pd.to_datetime(hourly.Time(), unit="s", utc=True),
        end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=hourly.Interval()),
        inclusive="left"
    )
}

# 处理所有成员数据
for variable in hourly_temperature_2m:
    member = variable.EnsembleMember()
    hourly_data[f"temperature_2m_member{member}"] = variable.ValuesAsNumpy()

# 将每小时数据转换为 DataFrame
hourly_dataframe = pd.DataFrame(data=hourly_data)
print("\nHourly Data Preview:")
print(hourly_dataframe)

# 处理每日数据
daily = response.Daily()
daily_data = {
    "date": pd.date_range(
        start=pd.to_datetime(daily.Time(), unit="s", utc=True),
        end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True),
        freq=pd.Timedelta(seconds=daily.Interval()),
        inclusive="left"
    ),
    "temperature_2m_max": daily.Variables(0).ValuesAsNumpy(),
    "temperature_2m_mean": daily.Variables(1).ValuesAsNumpy(),
    "temperature_2m_min": daily.Variables(2).ValuesAsNumpy(),
    "precipitation_sum": daily.Variables(3).ValuesAsNumpy()
}

# 将每日数据转换为 DataFrame
daily_dataframe = pd.DataFrame(data=daily_data)
print("\nDaily Data Preview:")
print(daily_dataframe)

# 保存结果到 CSV 文件
hourly_output_file_path = os.path.join('.', 'ensemble_hourly_weather_data.csv')
daily_output_file_path = os.path.join('.', 'ensemble_daily_weather_data.csv')
hourly_dataframe.to_csv(hourly_output_file_path, index=False, encoding='utf-8')
daily_dataframe.to_csv(daily_output_file_path, index=False, encoding='utf-8')

print(f"\nHourly data has been saved to {hourly_output_file_path}")
print(f"Daily data has been saved to {daily_output_file_path}")