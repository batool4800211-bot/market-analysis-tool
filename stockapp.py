"""
Market Data Analysis Tool - Web Version
Works on any device (phone, tablet, laptop)
Run: streamlit run market_app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import datetime
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# Page config - MUST BE FIRST COMMAND
st.set_page_config(
    page_title="Market Data Analysis Tool",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme
st.markdown("""
<style>
    .stApp {
        background-color: #000000;
    }
    .stMetric {
        background-color: #1a1a2e;
        border-radius: 10px;
        padding: 10px;
    }
    h1, h2, h3, p, .stMarkdown {
        color: white !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1a1a2e;
        border-radius: 8px;
        padding: 8px 16px;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("📊 MARKET DATA ANALYSIS TOOL")
st.markdown("### Real-Time Stock Analysis | Moving Averages | 10-Year Forecast | Target Checker")
st.markdown("---")

# Initialize session state
if 'live_mode' not in st.session_state:
    st.session_state.live_mode = False
if 'check_target' not in st.session_state:
    st.session_state.check_target = False
if 'target_price' not in st.session_state:
    st.session_state.target_price = 200.0

# Sidebar
with st.sidebar:
    st.header("🎮 CONTROLS")
    
    symbol = st.text_input("Stock Symbol:", value="AAPL").upper()
    
    st.markdown("**Quick Stocks:**")
    col1, col2, col3 = st.columns(3)
    
    if col1.button("AAPL"):
        symbol = "AAPL"
    if col2.button("TSLA"):
        symbol = "TSLA"
    if col3.button("MSFT"):
        symbol = "MSFT"
    
    col1, col2, col3 = st.columns(3)
    if col1.button("GOOGL"):
        symbol = "GOOGL"
    if col2.button("AMZN"):
        symbol = "AMZN"
    if col3.button("META"):
        symbol = "META"
    
    st.markdown("---")
    st.markdown("**PSX Stocks (Pakistan):**")
    col1, col2, col3 = st.columns(3)
    if col1.button("MARI"):
        symbol = "MARI.PSX"
    if col2.button("OGDC"):
        symbol = "OGDC.PSX"
    if col3.button("PPL"):
        symbol = "PPL.PSX"
    
    st.markdown("---")
    
    st.header("🎯 TARGET PRICE")
    target_input = st.number_input("Enter Target Price ($):", value=200.0, step=5.0)
    
    if st.button("✓ CHECK TARGET", use_container_width=True):
        st.session_state.check_target = True
        st.session_state.target_price = target_input
        st.success(f"Target set to ${target_input}")
    
    st.markdown("---")
    
    # Live mode button
    if st.button("🔴 START LIVE MODE" if not st.session_state.live_mode else "🟢 STOP LIVE MODE", 
                 use_container_width=True):
        st.session_state.live_mode = not st.session_state.live_mode
        if st.session_state.live_mode:
            st.success("🟢 LIVE MODE ACTIVE - Auto-refreshing every 30 seconds")
        else:
            st.info("Live mode stopped")
    
    if st.session_state.live_mode:
        st.info("🔄 Refreshing every 30 seconds...")

# Function to fetch data
@st.cache_data(ttl=30)
def fetch_data(symbol):
    try:
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period="2y")
        if hist.empty:
            return None
        hist = hist.reset_index()
        return hist
    except Exception:
        return None

# Main content
if symbol:
    with st.spinner(f"📊 Fetching {symbol} data..."):
        data = fetch_data(symbol)
    
    if data is not None and not data.empty:
        # Calculate indicators
        data['MA20'] = data['Close'].rolling(20).mean()
        data['MA50'] = data['Close'].rolling(50).mean()
        data['Returns'] = data['Close'].pct_change() * 100
        
        last_price = data['Close'].iloc[-1]
        prev_price = data['Close'].iloc[-2] if len(data) > 1 else last_price
        daily_pl = ((last_price - prev_price) / prev_price) * 100
        
        # 10-year forecast
        if len(data) > 252:
            annual_return = (last_price / data['Close'].iloc[-252]) - 1
            annual_return = max(-0.1, min(0.2, annual_return))
        else:
            annual_return = 0.08
        forecast_10y = last_price * ((1 + annual_return) ** 10)
        
        # Metrics Row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            delta_color = "normal" if daily_pl >= 0 else "inverse"
            st.metric("📅 Latest Price", f"${last_price:.2f}", 
                     delta=f"{daily_pl:+.2f}%", delta_color=delta_color)
        
        with col2:
            ma20_val = data['MA20'].iloc[-1] if not pd.isna(data['MA20'].iloc[-1]) else last_price
            ma50_val = data['MA50'].iloc[-1] if not pd.isna(data['MA50'].iloc[-1]) else last_price
            st.metric("📈 MA20 / MA50", f"${ma20_val:.0f} / ${ma50_val:.0f}")
        
        with col3:
            st.metric("🔮 10Y Forecast", f"${forecast_10y:.0f}")
        
        with col4:
            if st.session_state.check_target:
                target = st.session_state.target_price
                diff_percent = ((target - last_price) / last_price) * 100
                if target > last_price:
                    st.metric("🎯 Target Status", f"Need +{diff_percent:.1f}%", 
                             delta=f"Target: ${target:.0f}", delta_color="inverse")
                elif target < last_price:
                    st.metric("🎯 Target Status", f"Achieved! +{-diff_percent:.1f}%", 
                             delta=f"Target: ${target:.0f}", delta_color="normal")
                else:
                    st.metric("🎯 Target Status", "EXACT HIT!", delta="Perfect!")
            else:
                st.metric("🎯 Target Status", "Set target in sidebar")
        
        # Tabs for 5 charts
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📉 PRICE CHART", "📊 VOLUME", "🔮 FORECAST", "📈 RETURNS", "📊 DISTRIBUTION"
        ])
        
        with tab1:
            fig1 = go.Figure()
            fig1.add_trace(go.Scatter(x=data['Date'], y=data['Close'], 
                                      mode='lines', name='Close Price',
                                      line=dict(color='#3b82f6', width=2)))
            fig1.add_trace(go.Scatter(x=data['Date'], y=data['MA20'], 
                                      mode='lines', name='MA20',
                                      line=dict(color='#f97316', width=1.5, dash='dash')))
            fig1.add_trace(go.Scatter(x=data['Date'], y=data['MA50'], 
                                      mode='lines', name='MA50',
                                      line=dict(color='#a855f7', width=1.5, dash='dot')))
            
            if st.session_state.check_target:
                fig1.add_hline(y=st.session_state.target_price, line_dash="dash", 
                              line_color="#facc15", line_width=2,
                              annotation_text=f"🎯 Target: ${st.session_state.target_price:.0f}")
            
            fig1.update_layout(title=f"{symbol} - Price Chart with Moving Averages",
                              xaxis_title="Date", yaxis_title="Price ($)",
                              height=450, template="plotly_dark",
                              hovermode="x unified")
            fig1.update_xaxes(gridcolor='#333333')
            fig1.update_yaxes(gridcolor='#333333')
            st.plotly_chart(fig1, use_container_width=True)
        
        with tab2:
            colors = ['#10b981' if data['Close'].iloc[i] > data['Close'].iloc[i-1] 
                      else '#ef4444' for i in range(1, len(data))]
            colors.insert(0, '#10b981')
            
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(x=data['Date'], y=data['Volume'], 
                                  marker_color=colors, name='Volume',
                                  hovertemplate='Date: %{x}<br>Volume: %{y:,.0f}<extra></extra>'))
            fig2.update_layout(title=f"{symbol} - Trading Volume (Green=Up, Red=Down)",
                              xaxis_title="Date", yaxis_title="Volume",
                              height=450, template="plotly_dark")
            fig2.update_xaxes(gridcolor='#333333')
            fig2.update_yaxes(gridcolor='#333333')
            st.plotly_chart(fig2, use_container_width=True)
        
        with tab3:
            last_date = data['Date'].iloc[-1]
            forecast_dates = [last_date + datetime.timedelta(days=365*i) for i in range(1, 11)]
            forecast_prices = [last_price * ((1 + annual_return) ** i) for i in range(1, 11)]
            
            fig3 = go.Figure()
            fig3.add_trace(go.Scatter(x=data['Date'].iloc[-252:], y=data['Close'].iloc[-252:],
                                      mode='lines', name='Historical (Last Year)',
                                      line=dict(color='#3b82f6', width=2)))
            fig3.add_trace(go.Scatter(x=forecast_dates, y=forecast_prices,
                                      mode='lines+markers', name='10-Year Forecast',
                                      line=dict(color='#facc15', width=2, dash='dash'),
                                      marker=dict(size=8, color='#facc15')))
            fig3.update_layout(title=f"{symbol} - 10-Year Price Forecast",
                              xaxis_title="Date", yaxis_title="Price ($)",
                              height=450, template="plotly_dark")
            fig3.update_xaxes(gridcolor='#333333')
            fig3.update_yaxes(gridcolor='#333333')
            st.plotly_chart(fig3, use_container_width=True)
        
        with tab4:
            fig4 = go.Figure()
            return_colors = ['#10b981' if x > 0 else '#ef4444' for x in data['Returns']]
            fig4.add_trace(go.Bar(x=data['Date'], y=data['Returns'], 
                                  marker_color=return_colors, name='Daily Return %',
                                  hovertemplate='Date: %{x}<br>Return: %{y:.2f}%<extra></extra>'))
            fig4.add_hline(y=0, line_color="white", line_width=1)
            fig4.update_layout(title=f"{symbol} - Daily Profit/Loss Returns (%)",
                              xaxis_title="Date", yaxis_title="Return (%)",
                              height=450, template="plotly_dark")
            fig4.update_xaxes(gridcolor='#333333')
            fig4.update_yaxes(gridcolor='#333333')
            st.plotly_chart(fig4, use_container_width=True)
        
        with tab5:
            fig5 = go.Figure()
            fig5.add_trace(go.Histogram(x=data['Close'], nbinsx=50,
                                        marker_color='#ec4899', opacity=0.7,
                                        name='Price Distribution'))
            fig5.add_vline(x=data['Close'].mean(), line_dash="dash", 
                          line_color="#facc15", line_width=2,
                          annotation_text=f"Mean: ${data['Close'].mean():.0f}")
            fig5.add_vline(x=data['Close'].median(), line_dash="dash", 
                          line_color="#10b981", line_width=2,
                          annotation_text=f"Median: ${data['Close'].median():.0f}")
            fig5.update_layout(title=f"{symbol} - Price Distribution Histogram",
                              xaxis_title="Price ($)", yaxis_title="Frequency",
                              height=450, template="plotly_dark")
            fig5.update_xaxes(gridcolor='#333333')
            fig5.update_yaxes(gridcolor='#333333')
            st.plotly_chart(fig5, use_container_width=True)
        
        # Statistics Section
        st.markdown("---")
        st.subheader("📋 STATISTICAL SUMMARY")
        
        returns = data['Returns'].dropna()
        volatility_daily = returns.std()
        volatility_annual = volatility_daily * np.sqrt(252)
        sharpe = (returns.mean() / volatility_daily) * np.sqrt(252) if volatility_daily > 0 else 0
        total_return = ((last_price / data['Close'].iloc[0]) - 1) * 100
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📈 Mean Daily Return", f"{returns.mean():.4f}%")
            st.metric("📊 Daily Volatility", f"{volatility_daily:.4f}%")
        
        with col2:
            st.metric("⚠️ Annual Volatility", f"{volatility_annual:.2f}%")
            st.metric("🎯 Sharpe Ratio", f"{sharpe:.2f}")
        
        with col3:
            st.metric("💰 Total Return", f"{total_return:.2f}%")
            st.metric("🔽 Lowest Close", f"${data['Close'].min():.2f}")
        
        with col4:
            st.metric("🔼 Highest Close", f"${data['Close'].max():.2f}")
            st.metric("📅 Trading Days", f"{len(data)}")
        
        # Auto-refresh for live mode
        if st.session_state.live_mode:
            import time
            time.sleep(30)
            st.rerun()
        
    else:
        st.error(f"❌ No data found for {symbol}. Try: AAPL, TSLA, MSFT, GOOGL, or MARI.PSX")
        
else:
    st.info("📝 Enter a stock symbol in the sidebar to begin analysis")

# Footer
st.markdown("---")
st.markdown("📊 **Market Data Analysis Tool** | Data from Yahoo Finance | Live Mode Updates Every 30 Seconds")