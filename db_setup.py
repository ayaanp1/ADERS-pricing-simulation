import sqlite3
import pandas as pd

def create_db():
    conn = sqlite3.connect("p2p_energy_trading.db")
    cursor = conn.cursor()

    # Create the users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT,
        type TEXT,
        wallet_balance REAL,
        energy_balance REAL,
        token_balance REAL
    )
    """)

    # Create the trades table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        seller_id INTEGER,
        buyer_id INTEGER,
        energy_amount REAL,
        price_per_kwh REAL,
        timestamp TEXT
    )
    """)

    # Remove existing users to avoid duplicate entries
    cursor.execute("DELETE FROM users")
    conn.commit()

    # Number of prosumers and consumers (to be set dynamically)
    num_prosumers = 3  # You will adjust this in Streamlit
    num_consumers = 3  # You will adjust this in Streamlit

    # Create prosumers and consumers
    users = []
    for i in range(1, num_prosumers + 1):
        users.append((f"Prosumer{i}", "prosumer", 100.0, 50.0, 50.0))  # Starting wallet balance, energy balance, token balance

    for i in range(1, num_consumers + 1):
        users.append((f"Consumer{i}", "consumer", 100.0, 0.0, 50.0))  # Starting wallet balance, energy balance, token balance

    # Insert users into the database
    cursor.executemany("""
    INSERT INTO users (name, type, wallet_balance, energy_balance, token_balance)
    VALUES (?, ?, ?, ?, ?)
    """, users)

    conn.commit()
    conn.close()

# Run the function to create the database and populate users
create_db()
