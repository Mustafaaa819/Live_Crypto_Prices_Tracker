import json

with open("threshold.json") as thresh_file:
    threshold = json.load(thresh_file)

def check_threshold(prices):
    results = {}
    for coin, price in prices.items():
        if coin in threshold:
            target = threshold[coin]
            if price >= target:
                results[coin] = {"price": price, "status": "Target Hit"}
            else:
                percent = price / target
                results[coin] = {"price": price, "status": f"{percent:.0%} of Target"}
        else:
            results[coin] = {"price": price, "status": "No Target"}
    return results