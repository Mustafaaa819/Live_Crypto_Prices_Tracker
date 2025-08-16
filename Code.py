import requests
import json
import pandas as pd
from datetime import datetime
import os
from utils import logger

with open("coins.json") as coins_file:
    coins = json.load(coins_file)

def get_live_prices(coins):
    try:
        ids = ",".join(coins)
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd"
        response = requests.get(url)
        data = response.json()

        prices = {coin: data.get(coin, {}).get("usd") for coin in coins}
        logger.info(f"Live Prices fetched: {prices}")
        return prices

    except requests.exceptions.RequestException as e:
        logger.info(f"API Request Failed: {e}")
        return {}
    except Exception as e:
        logger.info(f"Unexpected Error: {e}")
        return {}


def save_live_prices(prices):
    if not prices:
        logger.warning(f"No latest Prices available")
        return

    os.makedirs("Data", exist_ok=True)

    #Saving the Latest Fetched Prices into prices.csv:
    df = pd.DataFrame(list(prices.items()), columns=["Coin", "USD"])
    df.to_csv("Data/prices.csv", index=False)
    logger.info(f"Latest Prices saved to Data/prices.csv")

    #Now Saving Historical Prices of Coins:
    df_history = df.copy()
    df_history.insert(0, "TimeStamp", datetime.now().strftime('%Y-%m-%d %I:%M:%S %p'))
    df_history.to_csv("Data/history.csv", index=False, mode="a", header=not os.path.exists("Data/history.csv"))
    logger.info("Historical prices Saved to Data/history.csv")















