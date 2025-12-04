import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# 1. PAGE SETUP & DESIGN
# -----------------------------------------------------------------------------
st.set_page_config(page_title="ProTrade X", layout="wide", page_icon="🚀")

# Custom CSS for "Colorful & Dark Theme" look
st.markdown("""
<style>
    /* Main Background Black/Dark Blue */
    .stApp {
        background-color: #0e1117;
    }
    
    /* Metrics Cards Styling (Glass effect) */
    div[data-testid="metric-container"] {
        background-color: #1e2530;
        border: 1px solid #2b333e;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        color: white;
    }
    
    /* Text Colors */
    h1, h2, h3 {
        color: #ffffff !important;
    }
    p, label {
        color: #b0b0b0 !important;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #161b22;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. SIDEBAR (CONTROLS)
# -----------------------------------------------------------------------------
st.sidebar.header("🔥 Market Control")
ticker = st.sidebar.text_input("Stock Symbol", value="TATAMOTORS.NS").upper()
period = st.sidebar.selectbox("Time Range", ["1mo", "3mo", "6mo", "1y", "5y"], index=3)
overlay = st.sidebar.multiselect("Technical Indicators", ["50 Day MA", "200 Day MA"], default=["50 Day MA"])

st.sidebar.markdown("---")
st.sidebar.info("Tip: Indian stocks ke liye .NS lagana na bhulein.")

# -----------------------------------------------------------------------------
# 3. MAIN APP LOGIC
# -----------------------------------------------------------------------------

# Title Section
st.title(f"🚀 {ticker} Dashboard")

# Data fetching with Error Handling
try:
    with st.spinner('Fetching live market data...'): # Loading animation
        stock = yf.Ticker(ticker)
        info = stock.info
        history = stock.history(period=period)
        
        # Agar data khali hai to error dikhao
        if history.empty:
            st.error("❌ Data nahi mila. Symbol check karein (Ex: RELIANCE.NS)")
            st.stop()

    # --- TOP METRICS SECTION (Colorful) ---
    current_price = info.get('currentPrice', 0)
    previous_close = info.get('previousClose', 0)
    
    # Calculate Change
    change_value = current_price - previous_close
    change_percent = (change_value / previous_close) * 100
    color_code = "normal" # Streamlit auto-colors delta green/red

    # 4 Columns layout
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("💰 Current Price", f"₹{current_price}", f"{change_percent:.2f}%", delta_color=color_code)
    with col2:
        st.metric("📈 Day High", f"₹{info.get('dayHigh', 0)}")
    with col3:
        st.metric("📉 Day Low", f"₹{info.get('dayLow', 0)}")
    with col4:
        st.metric("📊 Volume", f"{info.get('volume', 0):,}")

    st.markdown("---")

    # --- CHART SECTION (Dynamic Plotly) ---
    st.subheader("🔴🟢 Professional Chart")
    
    # Candlestick Chart
    fig = go.Figure()
    
    # 1. Candles add karna
    fig.add_trace(go.Candlestick(
        x=history.index,
        open=history['Open'],
        high=history['High'],
        low=history['Low'],
        close=history['Close'],
        name='Price'
    ))

    # 2. Moving Averages add karna (Dynamic Features)
    if "50 Day MA" in overlay:
        ma50 = history['Close'].rolling(window=50).mean()
        fig.add_trace(go.Scatter(x=history.index, y=ma50, mode='lines', name='50 MA', line=dict(color='orange', width=1.5)))
    
    if "200 Day MA" in overlay:
        ma200 = history['Close'].rolling(window=200).mean()
        fig.add_trace(go.Scatter(x=history.index, y=ma200, mode='lines', name='200 MA', line=dict(color='purple', width=1.5)))

    # 3. Chart Design Polish
    fig.update_layout(
        height=600,
        template="plotly_dark", # Dark theme for chart
        xaxis_rangeslider_visible=False,
        paper_bgcolor='rgba(0,0,0,0)', # Transparent background
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    st.plotly_chart(fig, use_container_width=True)

    # --- COMPANY INFO & FUNDAMENTALS ---
    c1, c2 = st.columns([2, 1])
    
    with c1:
        st.subheader("🏢 About Company")
        st.info(info.get('longBusinessSummary', 'Description not available'))
    
    with c2:
        st.subheader("📋 Key Ratios")
        # Custom HTML Table for clean look
        st.markdown(f"""
        <div style="background-color:#1e2530; padding:15px; border-radius:10px;">
            <p><b>Market Cap:</b> ₹{info.get('marketCap', 'N/A')}</p>
            <p><b>PE Ratio:</b> {info.get('trailingPE', 'N/A')}</p>
            <p><b>52 Wk High:</b> ₹{info.get('fiftyTwoWeekHigh', 'N/A')}</p>
            <p><b>52 Wk Low:</b> ₹{info.get('fiftyTwoWeekLow', 'N/A')}</p>
        </div>
        """, unsafe_allow_html=True)

except Exception as e:
    st.error(f"Error: {e}")