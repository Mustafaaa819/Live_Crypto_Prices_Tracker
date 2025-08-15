import requests
import json
from datetime import datetime
import pandas as pd
import os

def get_prices():
    coins = ["bitcoin","ethereum","dogecoin","ripple"]
    ids = ",".join(coins)
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd"
    response = requests.get(url).json()

    prices = {
        "BTC": response['bitcoin']['usd'],
        "ETH": response['ethereum']['usd'],
        "DOGE": response['dogecoin']['usd'],
        "XRP": response['ripple']['usd']
    }

    print(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    for coin, price in prices.items():
        print(f"{coin}: ${price}")
    return prices

prices = get_prices()
df = pd.DataFrame(list(prices.items()), columns=["Coin", "Price"])
#Saving the Latest prices (overwriting the existing prices)
df.to_csv("prices.csv", index=False)

#Save history of the prices
df_history = df.copy()
df_history.insert(0, "Timestamp", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
df_history.to_csv("price_history.csv", index=False, mode="a", header=not os.path.exists("price_history.csv"))






























