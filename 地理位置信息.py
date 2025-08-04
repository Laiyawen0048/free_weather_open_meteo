import requests
import pandas as pd
import os

# 定义搜索位置和API请求的参数
location_name = "Beijing"
count = 1  # 返回的结果数量
countryCode = "China"
language = "en"  # 返回结果的语言
format_request = "json"  # 返回数据的格式

# 构建API请求的URL
url = f"https://geocoding-api.open-meteo.com/v1/search?name={location_name}&count={count}&language={language}&format={format_request}"

# 发送请求并获取响应
response = requests.get(url)

# 检查响应状态
if response.status_code == 200:
    data = response.json()

    # 检查返回数据是否包含结果
    if 'results' in data and data['results']:
        # 转换为DataFrame
        results_df = pd.DataFrame(data['results'])

        # 打印预览
        print("Geocoding Results Preview:")
        print(results_df)

        # 保存结果到CSV文件
        output_file_path = os.path.join('.', 'geocoding_results.csv')
        results_df.to_csv(output_file_path, index=False, encoding='utf-8')
        print(f"\nGeocoding results have been saved to {output_file_path}")
    else:
        print("No results found for the specified location.")
else:
    print(f"Error: Received response code {response.status_code} from the API.")