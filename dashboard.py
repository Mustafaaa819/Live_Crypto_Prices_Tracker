import os
import time
import requests
import pandas as pd
import streamlit as st
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

# ----------------------------
# CONFIG & PAGE
# ----------------------------
st.set_page_config(page_title="Crypto Prices Tracker", layout="wide")
st.title("🚀 Live Crypto Prices Dashboard")

VS_CURRENCY = "usd"

# Friendly label -> CoinGecko ID
COINS = {
    "Bitcoin (BTC)": "bitcoin",
    "Ethereum (ETH)": "ethereum",
    "Solana (SOL)": "solana",
    "BNB (BNB)": "binancecoin",
    "Ripple (XRP)": "ripple",
    "Cardano (ADA)": "cardano",
    "Dogecoin (DOGE)": "dogecoin",
}

# ----------------------------
# SIDEBAR CONTROLS
# ----------------------------
st.sidebar.header("Controls")
coin_label = st.sidebar.selectbox("Coin", list(COINS.keys()), index=0)
coin_id = COINS[coin_label]

days_option = st.sidebar.selectbox(
    "History Range",
    options=[1, 7, 30, 90, 180, 365, "max"],
    index=2,  # default 30
    help="Number of days of history to fetch (or 'max')."
)

auto_refresh = st.sidebar.checkbox("Auto-refresh", value=True)
refresh_sec = st.sidebar.slider("Refresh every (seconds)", 10, 120, 30)
if auto_refresh:
    st_autorefresh(interval=refresh_sec * 1000, key="refresh")

# ----------------------------
# API HELPERS (cached)
# ----------------------------
@st.cache_data(ttl=60)
def fetch_current_price(coin: str, vs: str = VS_CURRENCY):
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": coin,
        "vs_currencies": vs,
        "include_24hr_change": "true",
    }
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    data = r.json()
    if coin not in data or vs not in data[coin]:
        raise ValueError("Unexpected price payload from API.")
    price = data[coin][vs]
    # CoinGecko uses 'usd_24h_change'
    change_key = f"{vs}_24h_change"
    change_24h = data[coin].get(change_key, None)
    return price, change_24h

@st.cache_data(ttl=60)
def fetch_market_chart(coin: str, vs: str = VS_CURRENCY, days=30):
    url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart"
    params = {"vs_currency": vs, "days": days}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    payload = r.json()
    prices = payload.get("prices", [])
    if not prices:
        raise ValueError("Empty 'prices' from API.")
    df = pd.DataFrame(prices, columns=["timestamp_ms", "price"])
    df["timestamp"] = pd.to_datetime(df["timestamp_ms"], unit="ms")
    df = df.drop(columns=["timestamp_ms"])
    return df

# ----------------------------
# DATA FETCH + UI
# ----------------------------
col1, col2, col3 = st.columns([1.2, 1, 1])

with col1:
    st.subheader("💰 Latest Price")
try:
    price, change_24h = fetch_current_price(coin_id, VS_CURRENCY)
    chg_fmt = None if change_24h is None else round(change_24h, 2)
    delta = None if chg_fmt is None else f"{chg_fmt}%"
    st.metric(
        label=f"{coin_label} (vs {VS_CURRENCY.upper()})",
        value=f"${price:,.2f}",
        delta=delta
    )
except requests.exceptions.HTTPError as e:
    status = getattr(e.response, "status_code", "unknown")
    if status == 429:
        st.error("Rate limited by API (HTTP 429). Please reduce refresh rate.")
    else:
        st.error(f"Price fetch failed (HTTP {status}).")
except Exception as e:
    st.error(f"Price fetch failed: {e}")

with col2:
    st.write("")
    st.caption("Data Source: CoinGecko (live)")
with col3:
    st.write("")
    st.caption(f"Last reload: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")

st.divider()

st.subheader(f"📈 {coin_label} Price History")
try:
    df_hist = fetch_market_chart(coin_id, VS_CURRENCY, days=days_option)
    # Plotly line chart
    fig = px.line(
        df_hist,
        x="timestamp",
        y="price",
        labels={"timestamp": "Time", "price": f"Price ({VS_CURRENCY.upper()})"},
        title=f"{coin_label} — Last {days_option} days" if days_option != "max" else f"{coin_label} — Max History"
    )
    fig.update_traces(line=dict(width=2))
    fig.update_xaxes(rangeslider_visible=True)
    fig.update_layout(template="plotly_dark", height=600, hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Show raw data"):
        st.dataframe(df_hist, use_container_width=True)

except requests.exceptions.HTTPError as e:
    status = getattr(e.response, "status_code", "unknown")
    if status == 429:
        st.error("Rate limited by API (HTTP 429). Try a longer refresh interval.")
    else:
        st.error(f"History fetch failed (HTTP {status}).")
except Exception as e:
    st.error(f"History fetch failed: {e}")
