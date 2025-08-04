import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
import os

# Setup the Open-Meteo API client with cache and retry on error
cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

# 定义请求参数
params = {
    "latitude": 30,
    "longitude": 104,
    "start_date": "1950-01-01",
    "end_date": "2050-12-31",
    "models": ["FGOALS_f3_H"],#默认调用第一个模型，且每个模型各具特色和优势。
    # "models": ["CMCC_CM2_VHR4", "FGOALS_f3_H", "HiRAM_SIT_HR", "MRI_AGCM3_2_S", "EC_Earth3P_HR", "MPI_ESM1_2_XR","NICAM16_8S"],
    "daily": "temperature_2m_max,temperature_2m_min,rain_sum"
}

# 使用 Open Meteo API
url = "https://climate-api.open-meteo.com/v1/climate"
responses = openmeteo.weather_api(url, params=params)

# 处理第一个位置的响应
response = responses[0]
if response:
    print(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
    print(f"Elevation: {response.Elevation()} m asl")
    print(f"Timezone: {response.Timezone()}{response.TimezoneAbbreviation()}")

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
        "temperature_2m_min": daily.Variables(1).ValuesAsNumpy(),
        "rain_sum": daily.Variables(2).ValuesAsNumpy()
    }

    # 转换为 DataFrame
    daily_dataframe = pd.DataFrame(data=daily_data)
    print(daily_dataframe)
    # 将结果保存到 CSV 文件
    output_file_path = os.path.join('.', 'climate_data.csv')  # 将结果保存在当前目录下
    daily_dataframe.to_csv(output_file_path, index=False, encoding='utf-8')  # 保存为 CSV 文件
    print(f"数据已保存到 {output_file_path}")

else:
    print("未能获取气候数据。")
