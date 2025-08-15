import json

with open("threshold.json") as thresh_file:
    threshold = json.load(thresh_file)

def check_threshold(prices):
    for coin, price in prices.items():
        if coin in threshold:
            threshold_price = threshold[coin]
            if price >= threshold_price:
                print(f"\033[92mALERT 🚀 {coin.upper()} hit {price} USD (Target {threshold_price})\033[0m")
            else:
                print(f"\033[93m{coin.upper()} is at {price} USD (Target {threshold_price})\033[0m")