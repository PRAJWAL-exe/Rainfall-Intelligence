import pandas as pd
import json
import numpy as np

def process():
    print("Loading dataset...")
    df = pd.read_excel('dataset/india_weather_rainfall_data.xlsx')
    print("Loaded. Processing...")
    
    # Extract year from date_of_record to group by year
    df['date_of_record'] = pd.to_datetime(df['date_of_record'])
    df['year'] = df['date_of_record'].dt.year
    df['month_idx'] = df['date_of_record'].dt.month - 1 # 0 to 11
    
    # We will use district as the primary key
    districts = df['district'].dropna().unique()
    
    cityData = {}
    
    for dist in districts:
        dist_df = df[df['district'] == dist]
        
        # We need monthly averages
        # Rainfall: Total monthly rainfall per year -> then average across years
        monthly_rainfall_sums = dist_df.groupby(['year', 'month_idx'])['rainfall'].sum().reset_index()
        avg_monthly_rainfall = monthly_rainfall_sums.groupby('month_idx')['rainfall'].mean()
        
        # Temperature: just average of avg_temp per month
        avg_temp = dist_df.groupby('month_idx')['avg_temp'].mean()
        
        # Wind Speed: average wind_speed per month
        avg_wind = dist_df.groupby('month_idx')['wind_speed'].mean()
        
        # Rainy days: count of days with rainfall > 0 per year-month -> average across years
        rainy_days_df = dist_df[dist_df['rainfall'] > 0].groupby(['year', 'month_idx']).size().reset_index(name='rainy_days')
        avg_rainy_days = rainy_days_df.groupby('month_idx')['rainy_days'].mean()
        
        # Fill missing months with 0
        rainfall_arr = [0]*12
        temp_arr = [0]*12
        wind_arr = [0]*12
        rainy_days_arr = [0]*12
        
        for m in range(12):
            if m in avg_monthly_rainfall:
                rainfall_arr[m] = round(avg_monthly_rainfall[m], 1)
            if m in avg_temp:
                temp_arr[m] = round(avg_temp[m], 1)
            if m in avg_wind:
                wind_arr[m] = round(avg_wind[m], 1)
            if m in avg_rainy_days:
                rainy_days_arr[m] = round(avg_rainy_days[m], 0)
                
        # Basic district info
        lat = dist_df['latitude'].mean()
        lng = dist_df['longitude'].mean()
        state = dist_df['state'].iloc[0] if not dist_df.empty else ""
        
        cityData[str(dist)] = {
            "region": str(state),
            "lat": round(float(lat), 2) if pd.notnull(lat) else 0.0,
            "lng": round(float(lng), 2) if pd.notnull(lng) else 0.0,
            "rainfall": rainfall_arr,
            "temp": temp_arr,
            "humidity": wind_arr, # We'll call it humidity here, but update UI to 'Wind Speed' to avoid huge rewrites of objects
            "rainyDays": [int(x) for x in rainy_days_arr],
            "desc": f"Weather data for {dist}, {state}",
            "mapX": 200, 
            "mapY": 230,
            "color": "#1565c0",
            "recs": {
                "default": [{"n": f"Explore {dist}", "t": "City", "e": "📍", "badge": "Local"}]
            }
        }
        
    with open('processed_city_data.json', 'w') as f:
        json.dump(cityData, f)
    
    print("Done! Saved to processed_city_data.json")

if __name__ == '__main__':
    process()
