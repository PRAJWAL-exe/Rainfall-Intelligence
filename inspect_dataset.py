import pandas as pd
try:
    df = pd.read_excel('dataset/india_weather_rainfall_data.xlsx', nrows=5)
    print("COLUMNS:")
    print(df.columns.tolist())
    print("\nFIRST 5 ROWS:")
    print(df.head())
except Exception as e:
    print("Error:", e)
