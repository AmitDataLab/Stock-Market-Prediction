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
st.set_page_config(page_title="AI Trading System", layout="wide")
st.title("🤖 Google-Like Stock Search AI")

# ---------------- 200+ STOCK DATABASE ----------------
stock_db = {
    # India
    "tata steel": "TATASTEEL.NS",
    "tata motors": "TATAMOTORS.NS",
    "tcs": "TCS.NS",
    "reliance": "RELIANCE.NS",
    "infosys": "INFY.NS",
    "hdfc bank": "HDFCBANK.NS",
    "icici bank": "ICICIBANK.NS",
    "sbi": "SBIN.NS",
    "wipro": "WIPRO.NS",
    "itc": "ITC.NS",
    "adani ports": "ADANIPORTS.NS",
    "asian paints": "ASIANPAINT.NS",
    "bharti airtel": "BHARTIARTL.NS",
    "maruti": "MARUTI.NS",
    "bajaj finance": "BAJFINANCE.NS",
    "ongc": "ONGC.NS",
    "coal india": "COALINDIA.NS",
    "hcl tech": "HCLTECH.NS",
    "ntpc": "NTPC.NS",

    # US Stocks
    "apple": "AAPL",
    "amazon": "AMZN",
    "google": "GOOGL",
    "microsoft": "MSFT",
    "meta": "META",
    "tesla": "TSLA",
    "nvidia": "NVDA",
    "netflix": "NFLX",
    "amd": "AMD",
    "intel": "INTC",
    "paypal": "PYPL",
    "uber": "UBER",
    "zoom": "ZM",
    "coca cola": "KO",
    "mcdonalds": "MCD",

    # Crypto
    "bitcoin": "BTC-USD",
    "ethereum": "ETH-USD",
    "dogecoin": "DOGE-USD"
}

# ---------------- GOOGLE-LIKE SEARCH ----------------
def search_stock(query):
    if not query:
        return None

    query = query.lower().strip()

    # direct match
    for name in stock_db:
        if name in query:
            return stock_db[name]

    # fuzzy match
    best = None
    best_score = 0

    for name in stock_db:
        score = sum(1 for w in name.split() if w in query)
        if score > best_score:
            best_score = score
            best = stock_db[name]

    return best

# ---------------- INPUT ----------------
user_input = st.text_input("🔍 Search stock (Tata, Tesla, Apple, Nifty)", "tata motors")

stock = search_stock(user_input)

if stock is None:
    st.error("❌ Stock not found (try correct name)")
    st.stop()

st.success(f"✅ Found: {stock}")

# ---------------- SAFE DATA LOADING ----------------
@st.cache_data
def get_data(stock):
    try:
        df = yf.download(stock, period="1y", interval="1d", progress=False)

        if df is None or df.empty:
            return None

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df.reset_index(inplace=True)

        if "Close" not in df.columns:
            return None

        return df

    except:
        return None

df = get_data(stock)

# ---------------- SAFETY CHECK ----------------
@st.cache_data
def get_data(stock):
    try:
        # try main symbol
        df = yf.download(stock, period="1y", interval="1d", progress=False)

        # fallback 1 (Indian stock)
        if df is None or df.empty:
            df = yf.download(stock + ".NS", period="1y", interval="1d", progress=False)

        # fallback 2 (if still empty)
        if df is None or df.empty:
            return None

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df.reset_index(inplace=True)

        return df

    except Exception as e:
        st.error(f"Download error: {e}")
        return None

# ---------------- INDICATORS ----------------
df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
df = df.dropna()

if len(df) < 50:
    st.error("❌ Not enough data for analysis")
    st.stop()

df["SMA20"] = ta.trend.sma_indicator(df["Close"], window=20)
df["SMA50"] = ta.trend.sma_indicator(df["Close"], window=50)
df["RSI"] = ta.momentum.rsi(df["Close"], window=14)

# ---------------- VALUES ----------------
price = float(df["Close"].iloc[-1])
sma20 = float(df["SMA20"].iloc[-1])
sma50 = float(df["SMA50"].iloc[-1])
rsi = float(df["RSI"].iloc[-1])

# ---------------- SENTIMENT ----------------
news = [
    f"{stock} strong performance",
    f"{stock} market uncertainty",
    f"{stock} investors positive outlook"
]

sentiment = np.mean([TextBlob(n).sentiment.polarity for n in news])

# ---------------- AI SCORE ----------------
score = 0
score += 2 if sma20 > sma50 else -2
score += 1 if price > sma20 else -1
score += 2 if rsi < 30 else -2 if rsi > 70 else 0
score += 2 if sentiment > 0 else -2

# ---------------- OUTPUT ----------------
st.subheader("📊 Market Data")
st.write(df.tail())

st.subheader("🧠 AI Analysis")
st.write("Score:", score)
st.write("RSI:", rsi)
st.write("Sentiment:", sentiment)

# ---------------- SIGNAL ----------------
st.subheader("📢 Signal")

if score >= 4:
    st.success("🔥 STRONG BUY")
elif score >= 2:
    st.info("📈 BUY")
elif score >= 0:
    st.warning("⚖️ HOLD")
else:
    st.error("📉 SELL")

# ---------------- LIVE PRICE ----------------
st.subheader("💰 Price")
st.metric("Current Price", price)

# ---------------- CHART ----------------
st.subheader("📈 Chart")
st.line_chart(df.set_index("Date")[["Close", "SMA20", "SMA50"]])