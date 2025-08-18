# 🚀 Crypto Prices Tracker

A Python-based **automated cryptocurrency price tracker** with CLI alerts for coins and logging.  
It fetches live crypto prices at scheduled intervals, logs them to CSV and daily log files,  
and triggers **ANSI-colored threshold alerts** in the terminal when a coin hits your target price.

In initial phases of the development of this program, a **basic skeleton** was prepared in which coins and their prices were hardcoded, then the code was upgraded to more flexible manner in which coins and their prices were fetched and logging was added as a helper function to keep a track of the prices of coins, but before this I created d **coins_json** file in which the user writes down the coins they want to fetch prices, besides this I created a **threshold_alerts** for CLI alerts if a coin surpasses a specified threshold, it prints out the alerts in the terminal.

# 📍 Automation
I used Python **Scheduler** to automate the script, prices were fetched, were checked for threshold and then saved to prices.csv and history.csv. User can modify the the time, after how much seconds, minutes even hours in the **automation.py** script.

# Matplotlib_Graphs
- I used matplotlib library to plot graphs for the historical prices of Specified coins, then auto-detected the prices column and timeStamp column to avoid conflicts because hardcoding will cause issues(if there are spelling issues or something else related to specified words).
- Then I converted both of these columns into correct object notations because matplotlib accepts object.

# Dashboard Using Streamlit
- To be honest I've no idea about web development so i just copy pasted an online web app code from ChatGPT and integrated into my main prices fetching logic and Well it's not that good but something is better than nothing.
---

## 📌 Features
- **Live price fetching** — pulls the latest prices for your chosen coins.
- **Automated scheduler** — runs at your set interval using `schedule`.
- **Threshold alerts** — CLI notifications when a coin meets/exceeds your set target.
- **ANSI color-coded output** — visually appealing alerts for quick scanning.
- **Daily logs** — prices & events recorded in timestamped log files.
- **Configurable coins & thresholds** via JSON files.
- **Clean modular codebase** with utility scripts in `/utils`.

---


## Install Dependencies
pip install -r requirements.txt


# Usage
- **Set Your coins in coins.json
- ["bitcoin", "ethereum", "dogecoin", .....]


# Set Your Threshold in  threshold.py
- **{
  "bitcoin": 125000,
  "ethereum": 4000
}**


# Run the Automation
- **python automation.py**


# Example CLI Output
- ALERT 🚀 BITCOIN hit 125000 USD (Target 125000)
- ETHEREUM is at 3950 USD (Target 4000)


# 📄 Logs
- Daily logs are stored in /logs as tracker_DD-MM-YY.log.
- Includes detailed run history and errors.

# 🤝 Contributing
- Pull requests are welcome. For major changes, please open an issue first to  discuss what you’d like to change.

# 📜 License
MIT License — feel free to use and modify

# Built with ❤️ by mustafaa & Jarvis (GPT-5(not good enough as compared to GPT4😒))
