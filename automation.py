import json
import time
import schedule
from utils import logger
from utils.threshold_alerts import check_threshold
from Code import get_live_prices, save_live_prices
from utils.fancy_table import print_fancy_table


with open("coins.json") as coins_file:
    coins = json.load(coins_file)

def joB():
    logger.info(f"Running....")

    try:
        prices = get_live_prices(coins)
        result = check_threshold(prices)
        save_live_prices(prices)
        print_fancy_table(result, live=True)
        logger.info(f"Live-Prices fetched successfully")
    except Exception as e:
        logger.error(f"Unexpected Error: {e}")

def run_scheduler():
    schedule.every(10).seconds.do(joB)
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == '__main__':
    run_scheduler()













