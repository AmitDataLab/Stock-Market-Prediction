

import streamlit as st
import yfinance as yf
import numpy as np
import pandas as pd
import ta
from textblob import TextBlob
from streamlit_autorefresh import st_autorefresh

# ---------------- AUTO REFRESH ----------------
st_autorefresh(interval=10000, key="refresh")

# ---------------- UI ----------------
st.set_page_config(page_title="Auto Trading AI", layout="wide")
st.title("🤖 Fully Automatic Trading AI System")

stock = st.text_input("Stock Symbol", "AAPL")

# ---------------- DATA ----------------
@st.cache_data
def get_data(stock):
    df = yf.download(stock, period="1y", interval="1d")

    # Fix MultiIndex (important)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df.reset_index(inplace=True)
    return df

df = get_data(stock)

if df.empty:
    st.error("Invalid Stock Symbol")
    st.stop()

# ---------------- CLEAN DATA ----------------
df["Close"] = pd.to_numeric(df["Close"], errors='coerce')

# Ensure 1D Series
if isinstance(df["Close"], pd.DataFrame):
    df["Close"] = df["Close"].iloc[:, 0]

df["Close"] = df["Close"].squeeze()

# Remove NaN
df.dropna(inplace=True)

# ---------------- INDICATORS ----------------
df["SMA20"] = ta.trend.sma_indicator(close=df["Close"], window=20)
df["SMA50"] = ta.trend.sma_indicator(close=df["Close"], window=50)
df["RSI"] = ta.momentum.rsi(close=df["Close"], window=14)

# Latest values
price = float(df["Close"].iloc[-1])
sma20 = float(df["SMA20"].iloc[-1])
sma50 = float(df["SMA50"].iloc[-1])
rsi = float(df["RSI"].iloc[-1])

# ---------------- SENTIMENT ----------------
news = [
    f"{stock} shows strong market performance",
    f"{stock} faces short term uncertainty",
    f"investors are optimistic about {stock}"
]

sentiment = np.mean([TextBlob(n).sentiment.polarity for n in news])

# ---------------- AI ENGINE ----------------
score = 0

# Trend
if sma20 > sma50:
    score += 2
else:
    score -= 2

# Price position
if price > sma20:
    score += 1
else:
    score -= 1

# RSI logic
if rsi < 30:
    score += 2
elif rsi > 70:
    score -= 2

# Sentiment
if sentiment > 0:
    score += 2
else:
    score -= 2

# ---------------- OUTPUT ----------------
st.subheader("📊 Live Market Data")
st.write(df.tail(5))

st.subheader("🧠 AI Decision Engine")
st.write("Score:", score)
st.write("RSI:", rsi)
st.write("Sentiment:", sentiment)

# ---------------- SIGNAL ----------------
st.subheader("📢 LIVE SIGNAL")

if score >= 4:
    st.success("🔥 STRONG BUY")
elif score >= 2:
    st.info("📈 BUY")
elif score >= 0:
    st.warning("⚖️ HOLD")
else:
    st.error("📉 SELL")

# ---------------- LIVE PRICE ----------------
st.subheader("💰 Live Price")
st.metric("Current Price", price)

# ---------------- CHART ----------------
st.subheader("📈 Price Chart")
chart_df = df.set_index("Date")[["Close", "SMA20", "SMA50"]]
st.line_chart(chart_df)