import pandas as pd
import json

def process():
    print("Loading dataset...")
    df = pd.read_excel('dataset/india_weather_rainfall_data.xlsx')
    print(f"Dataset loaded. Total rows: {len(df)}")
    
    print("Unique districts:", df['district'].nunique())
    print("Unique stations:", df['station_name'].nunique())
    
    print("Sample districts:", df['district'].unique()[:20])

if __name__ == '__main__':
    process()
