import pandas as pd
import numpy as np
import random
from sklearn.model_selection import train_test_split
from xgboost import XGBRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error

# === Load processed weather data ===
model_df = pd.read_csv("cleaned_weather_data.csv")

# === Prepare features and labels for training ===
features = ['hour_sin', 'hour_cos', 'temp_lag1', 'temp_lag2', 'temp_lag3', 'rain']
target = 'temp'

X = model_df[features]
y = model_df[target]

# === Train/test split ===
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=True)

# === Train model ===
model = XGBRegressor(n_estimators=150, max_depth=6, learning_rate=0.025)
model.fit(X_train, y_train)

# === Evaluate model ===
y_pred = model.predict(X_test)
print("MAE:", mean_absolute_error(y_test, y_pred))
print("MSE:", mean_squared_error(y_test, y_pred))

# === Weather-based dynamic pricing function ===
def get_weather_based_price(temp, is_rain):
    price = 0.10  # base price in $/kWh
    if temp > 90:
        price += 0.05  # surcharge for high temps
    if is_rain:
        price -= 0.02  # discount for rainy conditions
    return round(price, 3)

# === Simulate a forecasted day with pricing ===
def simulate_day_from_early_morning_lags(rain_probability=0.0709):
    forecast = []

    # Use only rows at 3 AM
    morning_rows = model_df[model_df['hour'] == 3]
    sampled_row = morning_rows.sample(1).iloc[0]
    temp_lags = [sampled_row['temp_lag1'], sampled_row['temp_lag2'], sampled_row['temp_lag3']]

    print("Simulating from:")
    print(f"  Starting temp lags: {temp_lags}")

    for hour in range(24):
        is_rain = int(random.random() < rain_probability)
        hour_sin = np.sin(2 * np.pi * hour / 24)
        hour_cos = np.cos(2 * np.pi * hour / 24)

        input_features = [[hour_sin, hour_cos, *temp_lags, is_rain]]
        predicted_temp = model.predict(input_features)[0]

        price = get_weather_based_price(predicted_temp, is_rain)

        forecast.append({
            'hour': hour,
            'temp': predicted_temp,
            'is_rain': is_rain,
            'price_per_kWh': price
        })

        temp_lags = [predicted_temp] + temp_lags[:2]  # update lags for next hour

    return pd.DataFrame(forecast)

# === Run simulation if script is executed directly ===
if __name__ == "__main__":
    simulated_day = simulate_day_from_early_morning_lags()
    print(simulated_day)
