import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from weather_utils import simulate_day_from_early_morning_lags

# === Dynamic Pricing Function ===
def dynamic_pricing(demand, supply, base_price=1.0, supply_factor=100):
    price = base_price + (demand - supply) / supply_factor
    return max(price, 0.05)

# === Main Streamlit App ===
def main():
    st.title("\U0001F50B P2P Energy Trading Simulation")

    # === User Inputs ===
    st.sidebar.header("Simulation Controls")
    num_prosumers = st.sidebar.slider("Number of Prosumers", 1, 10, 3)
    num_consumers = st.sidebar.slider("Number of Consumers", 1, 10, 3)
    base_price = st.sidebar.slider("Base Market Price ($/kWh)", 0.05, 5.0, 1.0)
    energy_per_token_base = st.sidebar.slider("Base Energy per Token (kWh/token)", 0.5, 2.0, 1.28)

    # === Initial Balances ===
    prosumer_balances = [[50] for _ in range(num_prosumers)]
    consumer_balances = [[50] for _ in range(num_consumers)]
    prosumer_total_earned = [0 for _ in range(num_prosumers)]
    consumer_total_spent = [0 for _ in range(num_consumers)]
    avg_prices = []
    energy_per_token_list = []
    token_prices = []

    # === Simulate 24 Hours ===
    for hour in range(24):
        demand = np.random.randint(50, 100)
        supply = np.random.randint(40, 80)
        market_price = dynamic_pricing(demand, supply, base_price)
        avg_prices.append(market_price)

        # Dynamic energy per token
        fluctuation = np.random.uniform(-0.2, 0.2)
        hourly_energy_per_token = max(0.5, min(2.0, energy_per_token_base + fluctuation))
        energy_per_token_list.append(hourly_energy_per_token)

        # Token price = $/kWh * kWh/token
        token_price = market_price * hourly_energy_per_token
        token_prices.append(token_price)

        for i in range(num_prosumers):
            remaining_to_earn = max(0, 10 - prosumer_total_earned[i])
            earn = np.random.randint(0, min(2, remaining_to_earn + 1))
            prosumer_total_earned[i] += earn
            prosumer_balances[i].append(prosumer_balances[i][-1] + earn)

        for i in range(num_consumers):
            remaining_to_spend = max(0, 10 - consumer_total_spent[i])
            spend = np.random.randint(0, min(2, remaining_to_spend + 1))
            consumer_total_spent[i] += spend
            consumer_balances[i].append(consumer_balances[i][-1] - spend)

    hours = list(range(25))  # 0-24

    # === Prosumer Token Plot ===
    st.subheader("\U0001F4C8 Prosumer Token Balances Over Time")
    fig1, ax1 = plt.subplots(figsize=(10, 4))
    for i, balance in enumerate(prosumer_balances):
        ax1.plot(hours, balance, label=f"Prosumer {i+1}")
    ax1.set_xlabel("Hour")
    ax1.set_ylabel("Tokens")
    ax1.axhline(50, color='gray', linestyle='--', linewidth=0.8)
    ax1.legend()
    st.pyplot(fig1)

    # === Consumer Token Plot ===
    st.subheader("\U0001F4C9 Consumer Token Balances Over Time")
    fig2, ax2 = plt.subplots(figsize=(10, 4))
    for i, balance in enumerate(consumer_balances):
        ax2.plot(hours, balance, label=f"Consumer {i+1}")
    ax2.set_xlabel("Hour")
    ax2.set_ylabel("Tokens")
    ax2.axhline(50, color='gray', linestyle='--', linewidth=0.8)
    ax2.legend()
    st.pyplot(fig2)

    # === Market Price Plot ===
    st.subheader("\U0001F4B5 Market Price Over Time ($/kWh)")
    fig3, ax3 = plt.subplots(figsize=(10, 4))
    ax3.plot(range(1, 25), avg_prices, marker='o', label="Market Price")
    ax3.set_xlabel("Hour")
    ax3.set_ylabel("$/kWh")
    ax3.legend()
    st.pyplot(fig3)

    # === Token Price Plot ===
    st.subheader("\U0001F4B0 Token Price Over Time ($ per Token)")
    fig4, ax4 = plt.subplots(figsize=(10, 4))
    ax4.plot(range(1, 25), token_prices, marker='o', color='green', label="Token Price")
    ax4.set_xlabel("Hour")
    ax4.set_ylabel("$/Token")
    ax4.legend()
    st.pyplot(fig4)

    # === Final Summary ===
    st.subheader("\U0001F4CA Final Balances Summary")
    for i in range(num_prosumers):
        st.write(f"Prosumer {i+1}: {prosumer_balances[i][-1]} tokens (earned {prosumer_total_earned[i]})")
    for i in range(num_consumers):
        st.write(f"Consumer {i+1}: {consumer_balances[i][-1]} tokens (spent {consumer_total_spent[i]})")

    # === Weather Forecast Section ===
    st.header("\U0001F326️ Weather Forecast Simulation")
    rain_prob = st.slider("Chance of Rain", 0.0, 1.0, 0.07, step=0.01)

    if st.button("Simulate Weather Forecast"):
        forecast_df = simulate_day_from_early_morning_lags(rain_probability=rain_prob)

        st.subheader("\U0001F4C8 Temperature Forecast")
        fig5, ax5 = plt.subplots()
        ax5.plot(forecast_df["hour"], forecast_df["temp"], marker='o', color='orange')
        ax5.set_xlabel("Hour")
        ax5.set_ylabel("Temperature (°C)")
        ax5.grid(True)
        st.pyplot(fig5)

        st.subheader("\U0001F327️ Rain Prediction (Binary)")
        fig6, ax6 = plt.subplots()
        ax6.bar(forecast_df["hour"], forecast_df["is_rain"], color="skyblue")
        ax6.set_xlabel("Hour")
        ax6.set_ylabel("Rain (0 = No, 1 = Yes)")
        st.pyplot(fig6)

        st.subheader("📾 Forecast Data Table")
        st.dataframe(forecast_df)

if __name__ == "__main__":
    main()