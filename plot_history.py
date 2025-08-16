import pandas as pd
import matplotlib.pyplot as plt


def plot_historical_prices():
    df = pd.read_csv("Data/history.csv")

    #AutoDetect the TimeStamp:
    time_col = None
    for col in df.columns:
        if 'time' in col.lower():
            time_col = col
            break

    #list_comprehension version:
    #time_col = [col for col in df.columns if time_col in col]


    #AutoDetect the Price column:
    price_col = None
    for col in df.columns:
        if 'usd' in col.lower() or 'price' in col.lower():
            price_col = col
            break
    #list comprehension version of the above block.
    #price_col = [col for col in df.columns if 'usd' in col.lower() or 'price' in df.columns]

    #converting price_col and time_col in to correct objects because matplotlib accepts objects:
    df[time_col] = pd.to_datetime(df[time_col])
    df[price_col] = pd.to_numeric(df[price_col])

    df = df.dropna(subset=[price_col, time_col])

    plt.figure(figsize=(12, 6))
    for coin in df["Coin"].unique():
        coin_data = df[df["Coin"]==coin]
        plt.plot(coin_data[time_col], coin_data[price_col], label=coin.capitalize())

    plt.title("Crypto Prices Trend", fontsize=16)
    plt.xlabel("Time", fontsize=14)
    plt.ylabel("Price", fontsize=14)
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

plot_historical_prices()


