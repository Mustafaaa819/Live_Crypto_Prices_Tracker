import streamlit as st
import pandas as pd
import plotly.express as px

# Load data
prices = pd.read_csv("data/prices.csv")
history = pd.read_csv("data/history.csv")

st.set_page_config(page_title="Crypto Tracker", layout="wide")

st.title("📈 Real-Time Crypto Dashboard")


# --- Latest Prices Table ---
st.subheader("💰 Latest Prices")
st.dataframe(prices)

st.write("Select a coin below to see its trend.")

# --- Sidebar Selection ---
coin_options = history["Coin"].unique()
selected_coin = st.selectbox("Choose a coin", coin_options)

# --- Plotly Chart for Selected Coin ---
st.subheader(f"📊 {selected_coin} Price History")

# Filter history for the selected coin
coin_data = history[history["Coin"] == selected_coin]

fig = px.line(
    coin_data,
    x="TimeStamp",
    y="USD",
    title=f"{selected_coin} Price Trend",
    labels={"TimeStamp": "Time", "price": "Price (USD)"},
    markers=True
)

fig.update_traces(line=dict(width=2), marker=dict(size=5))
fig.update_layout(
    xaxis_title="Time",
    yaxis_title="Price (USD)",
    template="plotly_dark",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)
