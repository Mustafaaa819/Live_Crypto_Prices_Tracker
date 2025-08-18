import requests
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------
# Page config
# ---------------------------
st.set_page_config(page_title="Crypto Prices Tracker", layout="wide")
st.title("🚀 Live Crypto Prices Dashboard")

VS_CURRENCY = "usd"

# ---------------------------
# Cached API helpers
# ---------------------------
@st.cache_data(ttl=300)
def fetch_coin_list() -> pd.DataFrame:
    """All coins from CoinGecko: id, symbol, name."""
    url = "https://api.coingecko.com/api/v3/coins/list"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    # defensive: some clients return weird cases
    for col in ("id", "symbol", "name"):
        if col not in df.columns:
            df[col] = ""
    df["symbol"] = df["symbol"].astype(str).str.upper()
    # friendly label for UI
    df["label"] = df["name"] + " (" + df["symbol"] + ")"
    # drop duplicates on id just in case
    df = df.drop_duplicates(subset="id").reset_index(drop=True)
    return df[["id", "symbol", "name", "label"]]

@st.cache_data(ttl=60)
def fetch_simple_prices(coin_ids: list[str], vs: str = VS_CURRENCY) -> pd.DataFrame:
    """Current prices (and 24h change if available) for many coins."""
    if not coin_ids:
        return pd.DataFrame(columns=["id", "price", "change_24h"])
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": ",".join(coin_ids),
        "vs_currencies": vs,
        "include_24hr_change": "true",
    }
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    rows = []
    for cid in coin_ids:
        entry = data.get(cid, {})
        price = entry.get(vs)
        change = entry.get(f"{vs}_24h_change")
        rows.append({"id": cid, "price": price, "change_24h": change})
    return pd.DataFrame(rows)

@st.cache_data(ttl=60)
def fetch_market_chart(coin_id: str, vs: str = VS_CURRENCY, days=30) -> pd.DataFrame:
    """Historical prices for a single coin."""
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    params = {"vs_currency": vs, "days": days}
    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    payload = r.json()
    prices = payload.get("prices", [])
    if not prices:
        return pd.DataFrame(columns=["timestamp", "price"])
    df = pd.DataFrame(prices, columns=["timestamp_ms", "price"])
    df["timestamp"] = pd.to_datetime(df["timestamp_ms"], unit="ms")
    df = df.drop(columns=["timestamp_ms"])
    return df

# ---------------------------
# Sidebar — controls
# ---------------------------
st.sidebar.header("Controls")

# Manual refresh button clears cache to force fresh API calls
if st.sidebar.button("🔄 Refresh Data"):
    fetch_coin_list.clear()
    fetch_simple_prices.clear()
    fetch_market_chart.clear()
    st.cache_data.clear()

# Load coin list (cached)
try:
    coin_df = fetch_coin_list()
except requests.exceptions.HTTPError as e:
    st.error(f"Coin list fetch failed (HTTP {getattr(e.response, 'status_code', 'unknown')}).")
    st.stop()
except Exception as e:
    st.error(f"Coin list fetch failed: {e}")
    st.stop()

# Watchlist (multiple coins for table + alerts)
default_watch = ["bitcoin", "ethereum", "solana", "dogecoin"]
defaults_available = [c for c in default_watch if c in set(coin_df["id"])]
watchlist_ids = st.sidebar.multiselect(
    "Watchlist coins",
    options=coin_df["id"].tolist(),
    default=defaults_available or coin_df["id"].head(5).tolist(),
    help="Choose multiple coins to monitor in the table and for alerts.",
)

# Chart coin (single coin for clean UX)
# Build mapping id -> label for pretty display
id_to_label = dict(zip(coin_df["id"], coin_df["label"]))
label_to_id = dict(zip(coin_df["label"], coin_df["id"]))
default_chart_id = "bitcoin" if "bitcoin" in set(coin_df["id"]) else coin_df["id"].iloc[0]
chart_label = st.sidebar.selectbox(
    "Chart coin (single)",
    options=[id_to_label[cid] for cid in coin_df["id"]],
    index=[i for i, cid in enumerate(coin_df["id"]) if cid == default_chart_id][0],
    help="Pick one coin to plot as a time series with Plotly.",
)
chart_coin_id = label_to_id[chart_label]

days_option = st.sidebar.selectbox(
    "History Range",
    options=[1, 7, 30, 90, 180, 365, "max"],
    index=2,
    help="Number of days of history to fetch (or 'max')."
)

# Thresholds for alerts (per coin in watchlist)
st.sidebar.subheader("Threshold Alerts (USD)")
thresholds: dict[str, float] = {}
for cid in watchlist_ids:
    thresholds[cid] = st.sidebar.number_input(
        f"Alert if {id_to_label.get(cid, cid)} >",
        min_value=0.0,
        value=0.0,
        step=0.01,
        key=f"thr_{cid}",
    )

# ---------------------------
# Top row — metrics & meta
# ---------------------------
col1, col2, col3 = st.columns([1.3, 1, 1])

with col1:
    st.subheader("💰 Latest Price")
    try:
        curr_df = fetch_simple_prices([chart_coin_id], vs=VS_CURRENCY)
        if curr_df.empty or pd.isna(curr_df.iloc[0]["price"]):
            st.error("No price data returned for the selected coin.")
        else:
            price = float(curr_df.iloc[0]["price"])
            chg = curr_df.iloc[0]["change_24h"]
            delta = None if pd.isna(chg) else f"{round(chg, 2)}%"
            st.metric(
                label=f"{id_to_label.get(chart_coin_id, chart_coin_id)} (vs {VS_CURRENCY.upper()})",
                value=f"${price:,.2f}",
                delta=delta,
            )
    except requests.exceptions.HTTPError as e:
        status = getattr(e.response, "status_code", "unknown")
        if status == 429:
            st.error("Rate limited by API (HTTP 429). Please wait and try again.")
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

# ---------------------------
# Chart — single-coin Plotly
# ---------------------------
st.subheader(f"📈 {id_to_label.get(chart_coin_id, chart_coin_id)} Price History")
try:
    hist_df = fetch_market_chart(chart_coin_id, VS_CURRENCY, days=days_option)
    if hist_df.empty:
        st.info("No history returned for this coin.")
    else:
        fig = px.line(
            hist_df,
            x="timestamp",
            y="price",
            labels={"timestamp": "Time", "price": f"Price ({VS_CURRENCY.upper()})"},
            title=f"{id_to_label.get(chart_coin_id, chart_coin_id)} — Last {days_option} days"
            if days_option != "max"
            else f"{id_to_label.get(chart_coin_id, chart_coin_id)} — Max History",
        )
        fig.update_traces(line=dict(width=2))
        fig.update_xaxes(rangeslider_visible=True)
        fig.update_layout(template="plotly_dark", height=600, hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("Show raw history data"):
            st.dataframe(hist_df, use_container_width=True)
except requests.exceptions.HTTPError as e:
    status = getattr(e.response, "status_code", "unknown")
    if status == 429:
        st.error("Rate limited by API (HTTP 429). Try again in a bit.")
    else:
        st.error(f"History fetch failed (HTTP {status}).")
except Exception as e:
    st.error(f"History fetch failed: {e}")

st.divider()

# ---------------------------
# Watchlist table + alerts
# ---------------------------
st.subheader("👀 Watchlist — Live Prices")
try:
    wl_prices = fetch_simple_prices(watchlist_ids, vs=VS_CURRENCY)
    # Join labels for readability
    wl = wl_prices.merge(coin_df[["id", "label"]], on="id", how="left")
    wl = wl.rename(columns={"label": "Coin", "price": "Price (USD)", "change_24h": "24h Change (%)"})
    # Alerts
    alerts = []
    for _, row in wl.iterrows():
        thr = float(thresholds.get(row["id"], 0.0) or 0.0)
        price_val = row["Price (USD)"]
        if pd.notna(price_val) and thr > 0 and price_val > thr:
            alerts.append(f"🚨 {row['Coin']} crossed ${thr:,.2f} — now ${price_val:,.2f}")

    # Display
    st.dataframe(
        wl[["Coin", "Price (USD)", "24h Change (%)"]].sort_values("Coin"),
        use_container_width=True,
    )

    if alerts:
        st.warning("\n".join(alerts))
    else:
        st.success("✅ No alerts triggered")
except requests.exceptions.HTTPError as e:
    status = getattr(e.response, "status_code", "unknown")
    if status == 429:
        st.error("Rate limited by API (HTTP 429). Please slow down refreshes.")
    else:
        st.error(f"Watchlist fetch failed (HTTP {status}).")
except Exception as e:
    st.error(f"Watchlist fetch failed: {e}")
