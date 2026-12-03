import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock & Portfolio Dashboard", layout="wide")
st.title("Stock Trend Analysis and Portfolio Performance Dashboard")

tab1, tab2 = st.tabs(
    ["Part 1: Individual Stock Analysis", "Part 2: Portfolio Performance"]
)


def evaluate_indicators(df):
    """Computes technical indicators, individual signals, composite signal, and holding horizon."""
    close = df["Close"].squeeze()

    # Moving Averages
    ma5 = close.rolling(5).mean()
    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    ma100 = close.rolling(100).mean()

    # Bollinger Bands (20-day, 2 std dev)
    bb_std = close.rolling(20).std()
    bb_upper = ma20 + (2 * bb_std)
    bb_lower = ma20 - (2 * bb_std)

    # MACD (12, 26, 9)
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_signal

    # 14-day RSI (Wilder's method)
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    rsi_period = 14

    avg_gain = pd.Series(np.nan, index=close.index)
    avg_loss = pd.Series(np.nan, index=close.index)
    avg_gain.iloc[rsi_period] = gain.iloc[1 : rsi_period + 1].mean()
    avg_loss.iloc[rsi_period] = loss.iloc[1 : rsi_period + 1].mean()

    for i in range(rsi_period + 1, len(close)):
        avg_gain.iloc[i] = (
            avg_gain.iloc[i - 1] * (rsi_period - 1) + gain.iloc[i]
        ) / rsi_period
        avg_loss.iloc[i] = (
            avg_loss.iloc[i - 1] * (rsi_period - 1) + loss.iloc[i]
        ) / rsi_period

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.mask((avg_loss == 0) & (avg_gain > 0), 100)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss > 0), 0)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss == 0), 50)

    # Latest scalar values
    curr_price = float(close.iloc[-1])
    c_ma20 = float(ma20.iloc[-1])
    c_ma50 = float(ma50.iloc[-1])
    c_ma100 = float(ma100.iloc[-1])
    c_rsi = float(rsi.iloc[-1])
    c_macd = float(macd.iloc[-1])
    c_macd_sig = float(macd_signal.iloc[-1])
    c_bb_up = float(bb_upper.iloc[-1])
    c_bb_low = float(bb_lower.iloc[-1])

    # 1. Short-Term MA Trend (MA20 vs MA50)
    if curr_price > c_ma20 > c_ma50:
        ma_sig, ma_score = "BUY", 1
    elif curr_price < c_ma20 < c_ma50:
        ma_sig, ma_score = "SELL", -1
    else:
        ma_sig, ma_score = "HOLD", 0

    # 2. Golden / Death Cross (MA50 vs MA100)
    if c_ma50 > c_ma100:
        cross_sig, cross_score = "BUY (Golden Cross)", 1
    elif c_ma50 < c_ma100:
        cross_sig, cross_score = "SELL (Death Cross)", -1
    else:
        cross_sig, cross_score = "HOLD", 0

    # 3. RSI (14)
    if c_rsi < 30:
        rsi_sig, rsi_score = "BUY (Oversold)", 1
    elif c_rsi > 70:
        rsi_sig, rsi_score = "SELL (Overbought)", -1
    else:
        rsi_sig, rsi_score = "HOLD (Neutral)", 0

    # 4. MACD Momentum
    if c_macd > c_macd_sig:
        macd_sig_label, macd_score = "BUY (Bullish Crossover)", 1
    elif c_macd < c_macd_sig:
        macd_sig_label, macd_score = "SELL (Bearish Crossover)", -1
    else:
        macd_sig_label, macd_score = "HOLD", 0

    # 5. Bollinger Bands Mean Reversion
    if curr_price <= c_bb_low:
        bb_sig, bb_score = "BUY (At/Below Lower Band)", 1
    elif curr_price >= c_bb_up:
        bb_sig, bb_score = "SELL (At/Above Upper Band)", -1
    else:
        bb_sig, bb_score = "HOLD (Inside Bands)", 0

    total_score = ma_score + cross_score + rsi_score + macd_score + bb_score

    # Overall Consensus & Suggested Holding Horizon
    if total_score >= 2:
        overall_signal = "BUY"
        if cross_score == 1 and ma_score == 1:
            horizon = "3–12 Months (Long-Term Trend Alignment)"
        elif macd_score == 1:
            horizon = "2–6 Weeks (Medium-Term Momentum)"
        else:
            horizon = "3–14 Trading Days (Short-Term Oversold Bounce)"
    elif total_score <= -2:
        overall_signal = "SELL"
        if cross_score == -1 and ma_score == -1:
            horizon = "Exit / Avoid for 3–12 Months (Long-Term Downtrend)"
        elif macd_score == -1:
            horizon = "Exit / Re-evaluate in 2–6 Weeks (Bearish Momentum)"
        else:
            horizon = "Trim / Short-Term Pullback (3–14 Trading Days)"
    else:
        overall_signal = "HOLD"
        horizon = "1–4 Weeks (Wait for Indicator Confirmation)"

    breakdown = [
        {"Indicator": "Short-Term Trend (Price vs MA20/MA50)", "Value": f"${curr_price:.2f} / ${c_ma20:.2f} / ${c_ma50:.2f}", "Signal": ma_sig, "Typical Horizon": "1–3 Months"},
        {"Indicator": "Long-Term Cross (MA50 vs MA100)", "Value": f"MA50: ${c_ma50:.2f} vs MA100: ${c_ma100:.2f}", "Signal": cross_sig, "Typical Horizon": "3–12+ Months"},
        {"Indicator": "MACD (12, 26, 9)", "Value": f"MACD: {c_macd:.2f} vs Sig: {c_macd_sig:.2f}", "Signal": macd_sig_label, "Typical Horizon": "2–6 Weeks"},
        {"Indicator": "14-Day RSI", "Value": f"{c_rsi:.2f}", "Signal": rsi_sig, "Typical Horizon": "1–2 Weeks"},
        {"Indicator": "Bollinger Bands (20, 2)", "Value": f"Range: ${c_bb_low:.2f} – ${c_bb_up:.2f}", "Signal": bb_sig, "Typical Horizon": "3–10 Trading Days"},
    ]

    series_dict = {
        "close": close,
        "ma5": ma5,
        "ma20": ma20,
        "ma50": ma50,
        "ma100": ma100,
        "bb_upper": bb_upper,
        "bb_lower": bb_lower,
        "macd": macd,
        "macd_signal": macd_signal,
        "macd_hist": macd_hist,
        "rsi": rsi,
    }

    return overall_signal, total_score, horizon, breakdown, series_dict


# ==========================================
# PART 1: INDIVIDUAL STOCK ANALYSIS
# ==========================================
with tab1:
    st.sidebar.header("Part 1: Single Stock Settings")
    ticker = st.sidebar.text_input("Enter Stock Ticker", value="BAC").upper()
    lookback = st.sidebar.selectbox(
        "Chart Display Window", ["6mo", "1y", "2y", "5y"], index=1
    )

    st.header(f"Individual Stock Analysis: {ticker}")

    # Download enough history so MA100, MACD, and Wilder's RSI are fully warmed up
    hist_data = yf.download(ticker, period="5y", auto_adjust=True, progress=False)

    if hist_data.empty or len(hist_data) < 105:
        st.error("Not enough historical data found. Please check the ticker symbol.")
    else:
        if isinstance(hist_data.columns, pd.MultiIndex):
            hist_data.columns = hist_data.columns.get_level_values(0)

        overall_signal, total_score, horizon, breakdown, s = evaluate_indicators(hist_data)

        # Slice series for user-selected chart window
        window_days = {"6mo": 126, "1y": 252, "2y": 504, "5y": len(hist_data)}[lookback]
        w_slice = slice(-window_days, None)

        # ------------------------------------------
        # COMPOSITE SIGNAL & HOLDING HORIZON BANNER
        # ------------------------------------------
        st.subheader("Multi-Indicator Signal & Holding Horizon")
        banner_msg = (
            f"### Overall Signal: **{overall_signal}** (Score: {total_score:+d} / 5)\n"
            f"**Suggested Holding Horizon:** {horizon}"
        )
        if overall_signal == "BUY":
            st.success(banner_msg)
        elif overall_signal == "SELL":
            st.error(banner_msg)
        else:
            st.warning(banner_msg)

        st.dataframe(pd.DataFrame(breakdown), use_container_width=True, hide_index=True)

        # Top Metrics
        daily_returns = s["close"].pct_change()
        ann_vol = daily_returns.rolling(20).std() * np.sqrt(252)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Latest Date", hist_data.index[-1].strftime("%Y-%m-%d"))
        col2.metric("Current Price", f"${float(s['close'].iloc[-1]):.2f}")
        col3.metric("Latest RSI (14)", f"{float(s['rsi'].iloc[-1]):.2f}")
        col4.metric("20-Day Annualized Vol", f"{float(ann_vol.iloc[-1]) * 100:.2f}%")

        # Chart 1: Moving Averages & Bollinger Bands
        st.subheader("Price, Moving Averages & Bollinger Bands")
        fig1, ax1 = plt.subplots(figsize=(12, 5))
        ax1.plot(s["close"].iloc[w_slice], label="Close Price", color="black", linewidth=1.5)
        ax1.plot(s["ma20"].iloc[w_slice], label="MA20", linestyle="--")
        ax1.plot(s["ma50"].iloc[w_slice], label="MA50")
        ax1.plot(s["ma100"].iloc[w_slice], label="MA100")
        ax1.fill_between(
            s["close"].iloc[w_slice].index,
            s["bb_lower"].iloc[w_slice],
            s["bb_upper"].iloc[w_slice],
            color="gray",
            alpha=0.15,
            label="Bollinger Bands (20, 2)",
        )
        ax1.legend(loc="upper left")
        ax1.set_ylabel("Price ($)")
        ax1.set_title(f"{ticker} Trend & Volatility Envelope")
        st.pyplot(fig1)

        # Chart 2: MACD & RSI Subplots
        st.subheader("Momentum Indicators: MACD & RSI (14)")
        fig2, axes = plt.subplots(
            2, 1, figsize=(12, 7), sharex=True, gridspec_kw={"height_ratios": [1, 1]}
        )

        # MACD
        axes[0].plot(s["macd"].iloc[w_slice], label="MACD (12, 26)", color="blue")
        axes[0].plot(s["macd_signal"].iloc[w_slice], label="Signal Line (9)", color="orange")
        hist_vals = s["macd_hist"].iloc[w_slice]
        colors = ["green" if v >= 0 else "red" for v in hist_vals]
        axes[0].bar(hist_vals.index, hist_vals, color=colors, alpha=0.4, label="Histogram")
        axes[0].axhline(0, color="gray", linestyle=":")
        axes[0].set_ylabel("MACD")
        axes[0].set_title(f"{ticker} MACD Momentum")
        axes[0].legend(loc="upper left")

        # RSI
        axes[1].plot(s["rsi"].iloc[w_slice], label="RSI (14)", color="purple")
        axes[1].axhline(70, color="red", linestyle="--", label="Overbought (70)")
        axes[1].axhline(30, color="green", linestyle="--", label="Oversold (30)")
        axes[1].set_ylim(0, 100)
        axes[1].set_ylabel("RSI")
        axes[1].set_xlabel("Date")
        axes[1].legend(loc="upper left")
        plt.tight_layout()
        st.pyplot(fig2)

        # Chart 3: Annualized Volatility
        st.subheader("20-Day Annualized Volatility")
        fig3, ax3 = plt.subplots(figsize=(12, 4))
        ax3.plot(
            ann_vol.iloc[w_slice] * 100,
            label="20-day Annualized Volatility",
            color="orange",
        )
        ax3.set_ylabel("Volatility (%)")
        ax3.set_xlabel("Date")
        ax3.legend()
        ax3.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig3)


# ==========================================
# PART 2: PORTFOLIO PERFORMANCE DASHBOARD
# ==========================================
with tab2:
    st.header("Portfolio Performance Analysis")

    st.sidebar.markdown("---")
    st.sidebar.header("Part 2: Portfolio Settings")
    tickers_input = st.sidebar.text_input(
        "Portfolio Tickers (comma-separated)", value="BAC, AAPL, MSFT, JPM"
    )
    weights_input = st.sidebar.text_input(
        "Portfolio Weights (comma-separated)", value="0.25, 0.25, 0.25, 0.25"
    )
    start_date = st.sidebar.date_input(
        "Portfolio Start Date", value=pd.to_datetime("2024-01-01")
    )
    initial_investment = st.sidebar.number_input(
        "Initial Investment ($)", min_value=100, value=10000, step=500
    )

    tickers_list = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]
    try:
        weights = np.array([float(w.strip()) for w in weights_input.split(",") if w.strip()])
    except ValueError:
        st.error("Weights must be valid numbers separated by commas.")
        st.stop()

    if len(tickers_list) != len(weights):
        st.error(
            f"Number of tickers ({len(tickers_list)}) must match number of weights ({len(weights)})."
        )
        st.stop()

    if not np.isclose(weights.sum(), 1.0):
        st.warning(
            f"Weights currently sum to {weights.sum():.2f}. Normalizing weights to sum to 1.00."
        )
        weights = weights / weights.sum()

    all_tickers = tickers_list + ["SPY"]
    port_raw = yf.download(
        all_tickers, start=start_date, auto_adjust=True, progress=False
    )["Close"]

    if port_raw.empty:
        st.error("Could not fetch portfolio data. Check ticker symbols and start date.")
    else:
        port_prices = port_raw[tickers_list].dropna()
        spy_prices = port_raw["SPY"].reindex(port_prices.index).ffill()

        port_daily_returns = port_prices.pct_change().dropna()
        portfolio_returns = port_daily_returns.dot(weights)
        spy_returns = spy_prices.pct_change().dropna()

        cum_portfolio = (1 + portfolio_returns).cumprod() * initial_investment
        cum_spy = (1 + spy_returns).cumprod() * initial_investment

        total_return = (cum_portfolio.iloc[-1] / initial_investment - 1) * 100
        ann_return = ((1 + portfolio_returns.mean()) ** 252 - 1) * 100
        ann_vol = portfolio_returns.std() * np.sqrt(252) * 100
        sharpe_ratio = (ann_return - 4.0) / ann_vol if ann_vol != 0 else 0

        p_col1, p_col2, p_col3, p_col4 = st.columns(4)
        p_col1.metric(
            "Ending Portfolio Value",
            f"${cum_portfolio.iloc[-1]:,.2f}",
            f"{total_return:.2f}%",
        )
        p_col2.metric("Annualized Return", f"{ann_return:.2f}%")
        p_col3.metric("Annualized Volatility", f"{ann_vol:.2f}%")
        p_col4.metric("Sharpe Ratio (Rf=4%)", f"{sharpe_ratio:.2f}")

        st.subheader("Cumulative Portfolio Value vs. S&P 500 (SPY)")
        fig_p1, ax_p1 = plt.subplots(figsize=(12, 5))
        ax_p1.plot(cum_portfolio, label="Your Portfolio", linewidth=2)
        ax_p1.plot(cum_spy, label="S&P 500 (SPY) Benchmark", linestyle="--")
        ax_p1.set_ylabel("Portfolio Value ($)")
        ax_p1.set_xlabel("Date")
        ax_p1.legend()
        ax_p1.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig_p1)

        col_left, col_right = st.columns([1, 1.4])

        with col_left:
            st.subheader("Portfolio Allocation")
            fig_p2, ax_p2 = plt.subplots(figsize=(6, 4))
            ax_p2.pie(weights, labels=tickers_list, autopct="%1.1f%%", startangle=90)
            ax_p2.axis("equal")
            st.pyplot(fig_p2)

        with col_right:
            st.subheader("Individual Stock Signals & Horizons")
            indiv_total_ret = (port_prices.iloc[-1] / port_prices.iloc[0] - 1) * 100
            indiv_ann_vol = port_daily_returns.std() * np.sqrt(252) * 100

            signals = []
            horizons = []
            for t in tickers_list:
                t_df = pd.DataFrame({"Close": port_prices[t]})
                if len(t_df) >= 105:
                    sig, _, hor, _, _ = evaluate_indicators(t_df)
                    signals.append(sig)
                    horizons.append(hor)
                else:
                    signals.append("HOLD")
                    horizons.append("Need >105 trading days")

            summary_df = pd.DataFrame({
                "Weight (%)": (weights * 100).round(1),
                "Total Return (%)": indiv_total_ret.round(2),
                "Ann. Vol (%)": indiv_ann_vol.round(2),
                "Signal": signals,
                "Suggested Horizon": horizons,
            })
            st.dataframe(summary_df, use_container_width=True)
