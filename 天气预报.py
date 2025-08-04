import requests
import pandas as pd

def get_weather_forecast(
        latitude: float,
        longitude: float,
        current_vars: list = None,
        hourly_vars: list = None,
        daily_vars: list = None,
        timezone: str = "auto",
        forecast_days: int = 7,
        temperature_unit: str = "celsius",
        wind_speed_unit: str = "kmh",
        geopotential_height_vars: list = None,
        **kwargs
) -> dict:
    """
    获取Open-Meteo天气预报数据
    """
    # API基础URL
    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    # 构建查询参数
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone,
        "forecast_days": forecast_days,
        "temperature_unit": temperature_unit,
        "wind_speed_unit": wind_speed_unit,
        **kwargs
    }

    # 添加天气变量参数
    if current_vars:
        params["current"] = ",".join(current_vars)
    if hourly_vars:
        params["hourly"] = ",".join(hourly_vars)
    if daily_vars:
        params["daily"] = ",".join(daily_vars)
    if geopotential_height_vars:
        params["geopotential_height"] = ",".join(geopotential_height_vars)

    # 发送API请求
    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()  # 检查HTTP错误

    return response.json()

def process_forecast_data(raw_data: dict) -> dict:
    """
    处理原始天气数据为结构化格式
    """
    processed = {}

    # 处理当前天气数据
    if 'current' in raw_data:
        current_df = pd.DataFrame([raw_data['current']])
        if 'time' in current_df.columns:
            current_df['time'] = pd.to_datetime(current_df['time'])
        processed['current'] = current_df

    # 处理小时预报数据
    if 'hourly' in raw_data:
        hourly_data = raw_data['hourly']
        hourly_df = pd.DataFrame(hourly_data)
        if 'time' in hourly_df.columns:
            hourly_df['time'] = pd.to_datetime(hourly_df['time'])
        processed['hourly'] = hourly_df

    # 处理每日预报数据
    if 'daily' in raw_data:
        daily_data = raw_data['daily']
        daily_df = pd.DataFrame(daily_data)
        if 'time' in daily_df.columns:
            daily_df['time'] = pd.to_datetime(daily_df['time'])
        processed['daily'] = daily_df

    # 处理气压等级变量
    if 'geopotential_height' in raw_data:
        geo_data = raw_data['geopotential_height']
        geo_df = pd.DataFrame(geo_data)
        if 'time' in geo_df.columns:
            geo_df['time'] = pd.to_datetime(geo_df['time'])
        processed['geopotential_height'] = geo_df

    return processed

# 使用示例
if __name__ == "__main__":
    # 获取成都天气预报
    raw_data = get_weather_forecast(
        latitude=30.67,
        longitude=104.06,
        current_vars=["temperature_2m", "wind_speed_10m", "weather_code"],
        hourly_vars=["temperature_2m", "relative_humidity_2m", "dew_point_2m"],
        geopotential_height_vars=["temperature_1000hPa", "relative_humidity_1000hPa"],  # 修改为正确的参数名
        daily_vars=["sunrise", "sunset", "temperature_2m_max", "temperature_2m_min"],
        forecast_days=7,
        wind_speed_unit="kmh"
    )

    # 处理数据
    processed_data = process_forecast_data(raw_data)

    # 查看当前天气
    print("当前天气:")
    print(processed_data['current'])

    # 查看小时预报
    print("\n小时预报:")
    print(processed_data['hourly'].head())

    # 查看每日预报
    print("\n每日预报:")
    print(processed_data['daily'])

    # 查看气压等级预报（如果存在）
    if 'geopotential_height' in processed_data:
        print("\n每日气压预报:")
        print(processed_data['geopotential_height'])
    else:
        print("\n没有气压预报数据。")