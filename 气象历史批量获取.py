import requests
import pandas as pd
import os
import time
from tqdm import tqdm

# 读取城市坐标文件
coords_path = r"C:\Users\沐阳\PycharmProjects\pythonProject3\free_weather_open-meteo\china_city_coordinates.xlsx"
cities_df = pd.read_excel(coords_path)

# 定义要请求的日期列表
target_dates = [
    "2020-07-01", "2020-12-01",
    "2021-07-01", "2021-12-01",
    "2022-07-01", "2022-12-01",
    "2023-07-01", "2023-12-01",
    "2024-07-01", "2024-12-01",
    "2025-07-01"
]

# 小时数据参数
hourly_params = "temperature_2m,relative_humidity_2m,dew_point_2m,precipitation,rain,cloud_cover"

# 为每个目标日期创建单独的数据集
for date in tqdm(target_dates, desc="Processing Dates"):
    all_cities_data = []

    for idx, row in tqdm(cities_df.iterrows(), total=len(cities_df), desc=f"Fetching {date}"):
        city = row['City']
        latitude = row['Latitude']
        longitude = row['Longitude']

        # 构建API请求URL
        url = f"https://archive-api.open-meteo.com/v1/archive"
        params = {
            'latitude': latitude,
            'longitude': longitude,
            'start_date': date,
            'end_date': date,
            'hourly': hourly_params,
            'timezone': 'Asia/Shanghai'
        }

        # 发送请求并处理响应
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            # 提取小时数据
            hourly_data = data.get('hourly', {})
            if not hourly_data:
                print(f"No hourly data for {city} on {date}")
                continue

            # 创建城市数据DataFrame
            city_df = pd.DataFrame({
                'time': hourly_data['time'],
                'temperature_2m': hourly_data['temperature_2m'],
                'relative_humidity_2m': hourly_data['relative_humidity_2m'],
                'dew_point_2m': hourly_data['dew_point_2m'],
                'precipitation': hourly_data['precipitation'],
                'rain': hourly_data['rain'],
                'cloud_cover': hourly_data['cloud_cover']
            })

            # 添加城市信息
            city_df['City'] = city
            city_df['Latitude'] = latitude
            city_df['Longitude'] = longitude

            all_cities_data.append(city_df)

            # 避免请求过于频繁
            time.sleep(0.5)

        except requests.exceptions.RequestException as e:
            print(f"Error fetching data for {city} on {date}: {e}")
        except KeyError as e:
            print(f"Data format error for {city} on {date}: {e}")

    # 合并所有城市的数据
    if all_cities_data:
        combined_df = pd.concat(all_cities_data, ignore_index=True)

        # 保存到CSV文件
        filename = f"weather_data_{date.replace('-', '')}.csv"
        filepath = os.path.join(os.path.dirname(coords_path), filename)
        combined_df.to_csv(filepath, index=False)
        print(f"Saved data for {date} to {filepath}")
    else:
        print(f"No data collected for {date}")

print("All data processing completed!")