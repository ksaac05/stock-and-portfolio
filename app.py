import time
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock, Portfolio & ETF Dashboard", layout="wide")
st.title("Stock Trend Analysis, Portfolio & ETF Screener Dashboard")

tab1, tab2, tab3, tab4 = st.tabs([
    "Part 1: Individual Stock Analysis",
    "Part 2: Portfolio Performance",
    "Part 3: Top 250 Stocks Screener",
    "Part 4: Notable ETFs Screener",
])

# Top 250 S&P 500 Stocks (by market cap / liquidity)
TOP_250_TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "BRK-B", "LLY", "AVGO", "TSLA",
    "JPM", "WMT", "UNH", "XOM", "V", "MA", "PG", "JNJ", "COST", "ORCL",
    "HD", "ABBV", "BAC", "KO", "MRK", "NFLX", "CRM", "CVX", "AMD", "PEP",
    "TMO", "LIN", "ACN", "MCD", "ADBE", "CSCO", "ABT", "WFC", "GE", "DHR",
    "QCOM", "INTU", "TXN", "PM", "IBM", "AMGN", "CAT", "VZ", "DIS", "NOW",
    "ISRG", "NEE", "GS", "AMAT", "PFE", "SPGI", "RTX", "CMCSA", "UNP", "T",
    "HON", "MS", "LOW", "AXP", "BKNG", "SYK", "BLK", "ELV", "COP", "TJX",
    "LMT", "ETN", "VRTX", "C", "PGR", "BA", "BSX", "SCHW", "MU", "ADI",
    "CB", "REGN", "MMC", "PLD", "MDT", "NKE", "DE", "UPS", "FI", "SBUX",
    "BMY", "LRCX", "GILD", "CI", "AMT", "KLAC", "PANW", "SO", "ICE", "MO",
    "MDLZ", "DUK", "SHW", "SNPS", "CL", "INTC", "ZTS", "CDNS", "WM", "EQIX",
    "CME", "ITW", "APH", "CMG", "MCK", "EOG", "SLB", "TDG", "PH", "CVS",
    "HCA", "MCO", "BDX", "NOC", "PYPL", "GD", "USB", "ORLY", "CSX", "TT",
    "FCX", "MAR", "PNC", "CRWD", "CTAS", "NXPI", "EMR", "ECL", "CEG", "WELL",
    "MMM", "ROP", "AJG", "TGT", "CARR", "MSI", "AON", "PCAR", "NSC", "APD",
    "PSX", "FDX", "WMB", "MPC", "COF", "AZO", "ADSK", "GM", "CPRT", "OXY",
    "PSA", "TRV", "F", "AFL", "HLT", "AIG", "DLR", "O", "SPG", "MET",
    "SRE", "TFC", "ROST", "BK", "CCI", "JCI", "GWW", "URI", "FTNT", "NEM",
    "KMB", "D", "ALL", "EW", "FIS", "AEP", "PCG", "DHI", "AMP", "VLO",
    "LHX", "HUM", "TEL", "LEN", "CTVA", "KMI", "OKE", "PRU", "PAYX", "CMI",
    "HES", "AME", "MPWR", "FANG", "STZ", "BKR", "ODFL", "KR", "FAST", "IDXX",
    "IT", "MSCI", "YUM", "CTSH", "OTIS", "RSG", "EXC", "CBRE", "PEG", "GIS",
    "GEHC", "VRSK", "SYY", "EL", "DOW", "XEL", "DD", "IR", "RCL", "EA",
    "BIIB", "GLW", "MCHP", "HWM", "ED", "KDP", "DG", "HPQ", "ACGL", "XYL",
    "ROK", "VMC", "MLM", "ETR", "WEC", "ON", "FICO", "NUE", "DAL", "TRGP"
]

# Notable ETFs across Broad Index, Tech/Growth, Sector SPDRs, Dividends, Bonds, Commodities & International
NOTABLE_ETFS = {
    # Broad Market & Index
    "SPY": "SPDR S&P 500 ETF",
    "VOO": "Vanguard S&P 500 ETF",
    "IVV": "iShares Core S&P 500 ETF",
    "VTI": "Vanguard Total Stock Market ETF",
    "QQQ": "Invesco QQQ Trust (Nasdaq-100)",
    "QQQM": "Invesco NASDAQ 100 ETF",
    "DIA": "SPDR Dow Jones Industrial Average ETF",
    "IWM": "iShares Russell 2000 Small-Cap ETF",
    "RSP": "Invesco S&P 500 Equal Weight ETF",
    "VT": "Vanguard Total World Stock ETF",
    # Growth, Value & Dividends
    "VUG": "Vanguard Growth ETF",
    "VTV": "Vanguard Value ETF",
    "VONG": "Vanguard Russell 1000 Growth ETF",
    "MGK": "Vanguard Mega Cap Growth ETF",
    "SCHD": "Schwab U.S. Dividend Equity ETF",
    "VIG": "Vanguard Dividend Appreciation ETF",
    "VYM": "Vanguard High Dividend Yield ETF",
    "JEPI": "JPMorgan Equity Premium Income ETF",
    "JEPQ": "JPMorgan Nasdaq Equity Premium Income ETF",
    "QUAL": "iShares MSCI USA Quality Factor ETF",
    "MTUM": "iShares MSCI USA Momentum Factor ETF",
    "USMV": "iShares MSCI USA Min Vol Factor ETF",
    # Tech, AI & Semiconductors
    "VGT": "Vanguard Information Technology ETF",
    "XLK": "Technology Select Sector SPDR",
    "SMH": "VanEck Semiconductor ETF",
    "SOXX": "iShares Semiconductor ETF",
    "ARKK": "ARK Innovation ETF",
    "IGV": "iShares Expanded Tech-Software ETF",
    "CIBR": "First Trust NASDAQ Cybersecurity ETF",
    # U.S. Sector SPDRs
    "XLF": "Financial Select Sector SPDR",
    "XLV": "Health Care Select Sector SPDR",
    "XLE": "Energy Select Sector SPDR",
    "XLI": "Industrial Select Sector SPDR",
    "XLY": "Consumer Discretionary Select SPDR",
    "XLP": "Consumer Staples Select Sector SPDR",
    "XLU": "Utilities Select Sector SPDR",
    "XLB": "Materials Select Sector SPDR",
    "XLRE": "Real Estate Select Sector SPDR",
    "XLC": "Communication Services Select SPDR",
    "KRE": "SPDR S&P Regional Banking ETF",
    "XBI": "SPDR S&P Biotech ETF",
    "ITA": "iShares U.S. Aerospace & Defense ETF",
    # International & Emerging Markets
    "VXUS": "Vanguard Total International Stock ETF",
    "VEA": "Vanguard FTSE Developed Markets ETF",
    "IEFA": "iShares Core MSCI EAFE ETF",
    "VWO": "Vanguard FTSE Emerging Markets ETF",
    "IEMG": "iShares Core MSCI Emerging Markets ETF",
    "FXI": "iShares China Large-Cap ETF",
    "EWJ": "iShares MSCI Japan ETF",
    # Fixed Income / Bonds & Cash
    "BND": "Vanguard Total Bond Market ETF",
    "AGG": "iShares Core U.S. Aggregate Bond ETF",
    "SGOV": "iShares 0-3 Month Treasury Bond ETF",
    "SHY": "iShares 1-3 Year Treasury Bond ETF",
    "IEF": "iShares 7-10 Year Treasury Bond ETF",
    "TLT": "iShares 20+ Year Treasury Bond ETF",
    "LQD": "iShares iBoxx Investment Grade Corp Bond",
    "HYG": "iShares iBoxx High Yield Corp Bond",
    "TIP": "iShares TIPS Bond ETF",
    # Commodities & Real Assets
    "GLD": "SPDR Gold Shares",
    "IAU": "iShares Gold Trust",
    "SLV": "iShares Silver Trust",
    "USO": "United States Oil Fund",
    "DBC": "Invesco DB Commodity Index Tracking",
    "VNQ": "Vanguard Real Estate Index ETF",
}

SIGNAL_ORDER = [
    "STRONG BUY",
    "BUY (Accumulate)",
    "HOLD (Bullish Lean)",
    "HOLD (Consolidating)",
    "HOLD (Bearish Lean)",
    "SELL / TRIM",
    "STRONG SELL",
]


def interpret_volatility(vol_pct):
    """Returns regime label, expected daily move, and plain-English significance for 20-day annualized volatility."""
    daily_move = vol_pct / np.sqrt(252)
    if vol_pct < 15.0:
        regime = "Low / Calm (<15%)"
        short_meaning = f"Low risk (~±{daily_move:.2f}%/day); steady trend"
        detailed_meaning = (
            f"**Low Volatility Regime ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move):** "
            "Price swings are unusually calm and institutional accumulation/distribution is orderly. "
            "Breakouts tend to be cleaner, and tighter stop-losses can be used without getting shaken out by random noise."
        )
    elif vol_pct < 25.0:
        regime = "Moderate / Normal (15–25%)"
        short_meaning = f"Normal swings (~±{daily_move:.2f}%/day); healthy liquidity"
        detailed_meaning = (
            f"**Moderate / Normal Volatility ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move):** "
            "Typical market behavior for established large-cap stocks and broad ETFs. "
            "Standard position sizing works well, and pullbacks to the 20-day moving average are generally routine."
        )
    elif vol_pct < 40.0:
        regime = "Elevated / Active (25–40%)"
        short_meaning = f"Wide swings (~±{daily_move:.2f}%/day); use wider stops"
        detailed_meaning = (
            f"**Elevated Volatility ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move):** "
            "Above-average price turbulence—often driven by earnings reactions, sector rotation, or macro headlines. "
            "Consider scaling in with smaller tranches and using wider stop-losses so normal intraday swings don't trigger premature exits."
        )
    else:
        regime = "High / Turbulent (>40%)"
        short_meaning = f"High risk (~±{daily_move:.2f}%/day); size down"
        detailed_meaning = (
            f"**High / Turbulent Volatility ({vol_pct:.2f}% annualized | ~±{daily_move:.2f}% expected daily move):** "
            "Extreme price swings and heightened uncertainty. Both upside spikes and sharp drawdowns are amplified—reduce position sizes "
            "and rely on limit orders rather than market orders."
        )
    return regime, short_meaning, detailed_meaning


def evaluate_indicators(df):
    """Computes technical indicators, 7-tier signals, holding horizon, volatility meaning, and actionable price levels."""
    close = df["Close"].squeeze().dropna()

    ma5 = close.rolling(5).mean()
    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    ma100 = close.rolling(100).mean()

    bb_std = close.rolling(20).std()
    bb_upper = ma20 + (2 * bb_std)
    bb_lower = ma20 - (2 * bb_std)

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_signal = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_signal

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

    # 20-Day Annualized Volatility
    daily_returns = close.pct_change()
    ann_vol = daily_returns.rolling(20).std() * np.sqrt(252)
    latest_vol_pct = float(ann_vol.iloc[-1]) * 100
    vol_regime, vol_short, vol_detailed = interpret_volatility(latest_vol_pct)

    curr_price = float(close.iloc[-1])
    c_ma20 = float(ma20.iloc[-1])
    c_ma50 = float(ma50.iloc[-1])
    c_ma100 = float(ma100.iloc[-1])
    c_rsi = float(rsi.iloc[-1])
    c_macd = float(macd.iloc[-1])
    c_macd_sig = float(macd_signal.iloc[-1])
    c_macd_hist = float(macd_hist.iloc[-1])
    prev_macd_hist = float(macd_hist.iloc[-2])
    c_bb_up = float(bb_upper.iloc[-1])
    c_bb_low = float(bb_lower.iloc[-1])

    # 1. Short-Term MA Trend (MA20 vs MA50)
    if curr_price > c_ma20 > c_ma50:
        ma_sig, ma_score = "Bullish (+1)", 1
    elif curr_price < c_ma20 < c_ma50:
        ma_sig, ma_score = "Bearish (-1)", -1
    else:
        ma_sig, ma_score = "Mixed / Neutral (0)", 0

    # 2. Golden / Death Cross (MA50 vs MA100)
    if c_ma50 > c_ma100:
        cross_sig, cross_score = "Golden Cross / Bullish (+1)", 1
    elif c_ma50 < c_ma100:
        cross_sig, cross_score = "Death Cross / Bearish (-1)", -1
    else:
        cross_sig, cross_score = "Neutral (0)", 0

    # 3. RSI (14)
    if c_rsi < 30:
        rsi_sig, rsi_score = "Oversold — Strong Buy (+2)", 2
    elif c_rsi > 70:
        rsi_sig, rsi_score = "Overbought — Strong Sell (-2)", -2
    elif c_rsi >= 55:
        rsi_sig, rsi_score = "Bullish Momentum (+0.5)", 0.5
    elif c_rsi <= 45:
        rsi_sig, rsi_score = "Weak Momentum (-0.5)", -0.5
    else:
        rsi_sig, rsi_score = "Neutral Range (0)", 0

    # 4. MACD Momentum
    if c_macd > c_macd_sig and c_macd_hist > prev_macd_hist:
        macd_sig_label, macd_score = "Bullish & Rising (+1)", 1
    elif c_macd > c_macd_sig:
        macd_sig_label, macd_score = "Bullish but Slowing (+0.5)", 0.5
    elif c_macd < c_macd_sig and c_macd_hist < prev_macd_hist:
        macd_sig_label, macd_score = "Bearish & Falling (-1)", -1
    else:
        macd_sig_label, macd_score = "Bearish but Recovering (-0.5)", -0.5

    # 5. Bollinger Band Position (%B)
    bb_pct = (curr_price - c_bb_low) / (c_bb_up - c_bb_low) if (c_bb_up - c_bb_low) != 0 else 0.5
    if bb_pct <= 0.15:
        bb_sig, bb_score = "Near Lower Band — Buy Zone (+1)", 1
    elif bb_pct >= 0.85:
        bb_sig, bb_score = "Near Upper Band — Trim Zone (-1)", -1
    else:
        bb_sig, bb_score = f"Mid-Channel ({bb_pct*100:.0f}%B) (0)", 0

    total_score = round(ma_score + cross_score + rsi_score + macd_score + bb_score, 1)

    support_level = min(c_ma20, c_ma50, c_bb_low)
    pullback_entry = max(c_bb_low, min(c_ma20, curr_price * 0.98))
    resistance_target = max(c_bb_up, curr_price * 1.05)

    if total_score >= 2.5:
        overall_signal = "STRONG BUY"
        horizon = "3–12 Months (Trend + Momentum Aligned)"
        short_action = f"Buy/Add above ${c_ma20:.2f}; target ${resistance_target:.2f}"
        action_plan = [
            f"**If you don't own it:** Enter a full or starter position near **${curr_price:.2f}** (or scale in on dips toward **${pullback_entry:.2f}**).",
            f"**If you already own it:** Hold and let winners run; consider adding shares while price stays above the 20-day MA (**${c_ma20:.2f}**).",
            f"**Risk & Target:** Watch **${resistance_target:.2f}** (Upper Bollinger Band) as initial upside target; set a trailing stop below **${c_ma50:.2f}** (50-day MA).",
        ]
    elif total_score >= 1.0:
        overall_signal = "BUY (Accumulate)"
        horizon = "2–8 Weeks (Early Uptrend / Momentum Build)"
        short_action = f"Scale in near ${curr_price:.2f}–${pullback_entry:.2f}; target ${c_bb_up:.2f}"
        action_plan = [
            f"**If you don't own it:** Dollar-cost average (buy 50% now around **${curr_price:.2f}**, 50% on a pullback to **${pullback_entry:.2f}**).",
            f"**If you already own it:** Hold existing shares; momentum favors upside as long as MACD stays above its signal line.",
            f"**Risk & Target:** First resistance at **${c_bb_up:.2f}**; protect downside below **${support_level:.2f}**.",
        ]
    elif total_score <= -2.5:
        overall_signal = "STRONG SELL"
        horizon = "Exit / Stay Out 3–12 Months"
        short_action = f"Exit position; wait to reclaim ${c_ma20:.2f}"
        action_plan = [
            f"**If you own it:** Exit or significantly reduce position near **${curr_price:.2f}**—both trend and momentum are pointing down.",
            f"**If you don't own it:** Avoid catching a falling knife. Wait until price reclaims **${c_ma20:.2f}** (20-day MA) or RSI drops below 30.",
            f"**Re-entry Watch:** Look for stabilization near lower support around **${c_bb_low:.2f}**.",
        ]
    elif total_score <= -1.0:
        overall_signal = "SELL / TRIM"
        horizon = "2–6 Weeks (Bearish Momentum / Overextended)"
        short_action = f"Trim profits; stop below ${c_ma20:.2f}"
        action_plan = [
            f"**If you own it:** Take partial profits or tighten stop-losses just below **${c_ma20:.2f}** (20-day MA).",
            f"**If you don't own it:** Stay patient on the sidelines; better risk/reward entry is likely near **${c_bb_low:.2f}**.",
            f"**Upgrade Trigger:** Signal improves to Hold/Buy if price closes back above **${max(c_ma20, c_ma50):.2f}**.",
        ]
    else:
        if total_score > 0:
            overall_signal = "HOLD (Bullish Lean)"
            lean_note = "Underlying trend is constructive, but price is mid-range without an immediate breakout trigger."
            short_action = f"Hold; buy dips near ${pullback_entry:.2f} or breakout > ${c_bb_up:.2f}"
        elif total_score < 0:
            overall_signal = "HOLD (Bearish Lean)"
            lean_note = "Momentum is softening, though not yet in a confirmed breakdown."
            short_action = f"Hold cautiously; protect with stop below ${support_level:.2f}"
        else:
            overall_signal = "HOLD (Consolidating)"
            lean_note = "Indicators are evenly balanced—asset is trading sideways in a range."
            short_action = f"Hold range (${pullback_entry:.2f}–${c_bb_up:.2f}); await breakout"

        horizon = "1–4 Weeks (Range-Bound / Awaiting Breakout)"
        action_plan = [
            f"**Why Hold:** {lean_note}",
            f"**If you own it:** Keep holding—no urgent sell trigger yet. Place a protective stop just below **${support_level:.2f}**.",
            f"**If you want to buy:** Don't chase at **${curr_price:.2f}**. Set a limit buy order near support at **${pullback_entry:.2f}**, OR wait for a confirmed breakout above **${c_bb_up:.2f}**.",
        ]

    breakdown = [
        {"Indicator": "Short-Term Trend (Price vs MA20/MA50)", "Current Reading": f"${curr_price:.2f} vs ${c_ma20:.2f} / ${c_ma50:.2f}", "Signal": ma_sig, "Horizon": "1–3 Months"},
        {"Indicator": "Long-Term Cross (MA50 vs MA100)", "Current Reading": f"MA50: ${c_ma50:.2f} vs MA100: ${c_ma100:.2f}", "Signal": cross_sig, "Horizon": "3–12+ Months"},
        {"Indicator": "MACD (12, 26, 9)", "Current Reading": f"MACD: {c_macd:.2f} | Sig: {c_macd_sig:.2f}", "Signal": macd_sig_label, "Horizon": "2–6 Weeks"},
        {"Indicator": "14-Day RSI", "Current Reading": f"{c_rsi:.2f}", "Signal": rsi_sig, "Horizon": "1–2 Weeks"},
        {"Indicator": "Bollinger Bands (20, 2)", "Current Reading": f"${c_bb_low:.2f} – ${c_bb_up:.2f}", "Signal": bb_sig, "Horizon": "3–10 Days"},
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
        "ann_vol": ann_vol,
    }

    metrics_dict = {
        "price": curr_price,
        "rsi": c_rsi,
        "ma20": c_ma20,
        "ma50": c_ma50,
        "vol_pct": latest_vol_pct,
        "vol_regime": vol_regime,
        "vol_short": vol_short,
        "vol_detailed": vol_detailed,
        "short_action": short_action,
    }

    return overall_signal, total_score, horizon, action_plan, breakdown, series_dict, metrics_dict


@st.cache_data(ttl=3600, show_spinner=False)
def scan_universe(tickers, name_map=None):
    """Downloads 6mo daily close prices in chunks and evaluates all tickers."""
    chunk_size = 50
    all_close_frames = []

    for i in range(0, len(tickers), chunk_size):
        batch = tickers[i : i + chunk_size]
        raw = yf.download(
            batch, period="6mo", auto_adjust=True, progress=False, threads=True
        )
        if not raw.empty:
            if isinstance(raw.columns, pd.MultiIndex):
                close_df = raw["Close"]
            else:
                close_df = raw[["Close"]].rename(columns={"Close": batch[0]})
            all_close_frames.append(close_df)
        time.sleep(0.4)

    if not all_close_frames:
        return pd.DataFrame()

    combined_close = pd.concat(all_close_frames, axis=1)
    combined_close = combined_close.loc[:, ~combined_close.columns.duplicated()]

    results = []
    for t in tickers:
        if t in combined_close.columns:
            s_close = combined_close[t].dropna()
            if len(s_close) >= 101:
                try:
                    sig, score, hor, _, _, _, m = evaluate_indicators(pd.DataFrame({"Close": s_close}))
                    ret_1m = ((s_close.iloc[-1] / s_close.iloc[-21]) - 1) * 100 if len(s_close) >= 21 else 0.0
                    row = {"Ticker": t}
                    if name_map is not None:
                        row["Fund Name"] = name_map.get(t, "")
                    row.update({
                        "Signal": sig,
                        "Score": score,
                        "Price ($)": round(m["price"], 2),
                        "1M Return (%)": round(float(ret_1m), 2),
                        "RSI (14)": round(m["rsi"], 1),
                        "Ann. Vol (%)": round(m["vol_pct"], 1),
                        "Volatility Signifies": m["vol_short"],
                        "Suggested Horizon": hor,
                        "What To Do": m["short_action"],
                    })
                    results.append(row)
                except Exception:
                    continue

    return pd.DataFrame(results)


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
    hist_data = yf.download(ticker, period="5y", auto_adjust=True, progress=False)

    if hist_data.empty or len(hist_data) < 105:
        st.error("Not enough historical data found. Please check the ticker symbol.")
    else:
        if isinstance(hist_data.columns, pd.MultiIndex):
            hist_data.columns = hist_data.columns.get_level_values(0)

        overall_signal, total_score, horizon, action_plan, breakdown, s, m = evaluate_indicators(hist_data)

        window_days = {"6mo": 126, "1y": 252, "2y": 504, "5y": len(hist_data)}[lookback]
        w_slice = slice(-window_days, None)

        st.subheader("Trading Signal & Action Plan")
        action_bullets = "\n".join([f"- {step}" for step in action_plan])
        banner_msg = (
            f"### Signal: **{overall_signal}** (Composite Score: {total_score:+.1f} / 5.5)\n"
            f"**Suggested Holding Horizon:** {horizon}\n\n"
            f"**What To Do Next:**\n{action_bullets}"
        )

        if "BUY" in overall_signal:
            st.success(banner_msg)
        elif "SELL" in overall_signal:
            st.error(banner_msg)
        else:
            st.info(banner_msg)

        st.dataframe(pd.DataFrame(breakdown), use_container_width=True, hide_index=True)

        # Top Metrics including Volatility Regime
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Latest Date", hist_data.index[-1].strftime("%Y-%m-%d"))
        col2.metric("Current Price", f"${m['price']:.2f}")
        col3.metric("Latest RSI (14)", f"{m['rsi']:.2f}")
        col4.metric("20-Day Ann. Vol", f"{m['vol_pct']:.2f}%")
        col5.metric("Volatility Regime", m["vol_regime"].split(" (")[0])

        # Explicit Volatility Significance Callout
        st.warning(f"**What Volatility Signifies for {ticker}:** {m['vol_detailed']}")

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

        st.subheader("Momentum Indicators: MACD & RSI (14)")
        fig2, axes = plt.subplots(
            2, 1, figsize=(12, 7), sharex=True, gridspec_kw={"height_ratios": [1, 1]}
        )

        axes[0].plot(s["macd"].iloc[w_slice], label="MACD (12, 26)", color="blue")
        axes[0].plot(s["macd_signal"].iloc[w_slice], label="Signal Line (9)", color="orange")
        hist_vals = s["macd_hist"].iloc[w_slice]
        colors = ["green" if v >= 0 else "red" for v in hist_vals]
        axes[0].bar(hist_vals.index, hist_vals, color=colors, alpha=0.4, label="Histogram")
        axes[0].axhline(0, color="gray", linestyle=":")
        axes[0].set_ylabel("MACD")
        axes[0].set_title(f"{ticker} MACD Momentum")
        axes[0].legend(loc="upper left")

        axes[1].plot(s["rsi"].iloc[w_slice], label="RSI (14)", color="purple")
        axes[1].axhline(70, color="red", linestyle="--", label="Overbought (70)")
        axes[1].axhline(30, color="green", linestyle="--", label="Oversold (30)")
        axes[1].set_ylim(0, 100)
        axes[1].set_ylabel("RSI")
        axes[1].set_xlabel("Date")
        axes[1].legend(loc="upper left")
        plt.tight_layout()
        st.pyplot(fig2)

        st.subheader("20-Day Annualized Volatility Over Time")
        fig3, ax3 = plt.subplots(figsize=(12, 4))
        ax3.plot(
            s["ann_vol"].iloc[w_slice] * 100,
            label="20-day Annualized Volatility",
            color="orange",
        )
        ax3.axhline(15, color="green", linestyle=":", label="Low/Normal Threshold (15%)")
        ax3.axhline(25, color="blue", linestyle=":", label="Elevated Threshold (25%)")
        ax3.axhline(40, color="red", linestyle=":", label="High/Turbulent Threshold (40%)")
        ax3.set_ylabel("Volatility (%)")
        ax3.set_xlabel("Date")
        ax3.legend(loc="upper left")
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

        col_left, col_right = st.columns([1, 1.6])

        with col_left:
            st.subheader("Portfolio Allocation")
            fig_p2, ax_p2 = plt.subplots(figsize=(6, 4))
            ax_p2.pie(weights, labels=tickers_list, autopct="%1.1f%%", startangle=90)
            ax_p2.axis("equal")
            st.pyplot(fig_p2)

        with col_right:
            st.subheader("Individual Stock Signals & Actionable Next Steps")
            indiv_total_ret = (port_prices.iloc[-1] / port_prices.iloc[0] - 1) * 100
            indiv_ann_vol = port_daily_returns.std() * np.sqrt(252) * 100

            signals = []
            horizons = []
            next_steps = []
            for t in tickers_list:
                t_df = pd.DataFrame({"Close": port_prices[t]})
                if len(t_df) >= 105:
                    sig, _, hor, _, _, _, m = evaluate_indicators(t_df)
                    signals.append(sig)
                    horizons.append(hor)
                    next_steps.append(m["short_action"])
                else:
                    signals.append("HOLD")
                    horizons.append("Need >105 trading days")
                    next_steps.append("Extend start date further back for full MA100 signal.")

            summary_df = pd.DataFrame({
                "Weight (%)": (weights * 100).round(1),
                "Return (%)": indiv_total_ret.round(2),
                "Vol (%)": indiv_ann_vol.round(2),
                "Signal": signals,
                "Horizon": horizons,
                "Actionable Guidance": next_steps,
            })
            st.dataframe(summary_df, use_container_width=True)


# ==========================================
# PART 3: TOP 250 STOCKS SCREENER
# ==========================================
with tab3:
    st.header("Top 250 U.S. Stocks — Signal Classification Screener")
    st.write(
        "Scans the top 250 S&P 500 stocks across all 5 technical indicators, classifies them into Buy/Hold/Sell tiers, and interprets each stock's annualized volatility."
    )
    st.info(
        "**Volatility Guide:** **<15%** = Low/Calm (steady trend, tighter stops) | **15–25%** = Moderate/Normal | **25–40%** = Elevated (wider swings, scale in) | **>40%** = High/Turbulent (size down, expect sharp moves)."
    )

    col_btn, col_search = st.columns([1, 2])
    with col_btn:
        if st.button("Refresh Stock Scan", use_container_width=True):
            st.cache_data.clear()
    with col_search:
        search_ticker = st.text_input("Filter Stocks by Ticker (optional)", placeholder="e.g., NVDA, JPM, TSLA").upper().strip()

    with st.spinner("Scanning Top 250 Stocks (cached for 1 hour)..."):
        screener_df = scan_universe(TOP_250_TICKERS)

    if screener_df.empty:
        st.error("Unable to fetch stock scan data right now. Please click 'Refresh Stock Scan' in a moment.")
    else:
        if search_ticker:
            screener_df = screener_df[screener_df["Ticker"].str.contains(search_ticker)]

        st.subheader("Stock Signal Distribution")
        m_cols = st.columns(7)
        for idx, sig_name in enumerate(SIGNAL_ORDER):
            count = int((screener_df["Signal"] == sig_name).sum())
            short_label = sig_name.replace("HOLD ", "HOLD\n")
            m_cols[idx].metric(short_label, f"{count}")

        st.markdown("---")

        for sig_name in SIGNAL_ORDER:
            bucket_df = (
                screener_df[screener_df["Signal"] == sig_name]
                .sort_values(by="Score", ascending=False)
                .reset_index(drop=True)
            )
            count = len(bucket_df)
            default_open = sig_name in ["STRONG BUY", "BUY (Accumulate)", "SELL / TRIM", "STRONG SELL"]

            with st.expander(f"{sig_name} — {count} Stocks", expanded=default_open):
                if bucket_df.empty:
                    st.write("No stocks currently fall into this category.")
                else:
                    st.dataframe(bucket_df, use_container_width=True, hide_index=True)


# ==========================================
# PART 4: NOTABLE ETFS SCREENER
# ==========================================
with tab4:
    st.header("Notable ETFs — Signal Classification Screener")
    st.write(
        "Scans major Broad Market, Tech/Semiconductor, Sector SPDR, Dividend, International, Bond, and Commodity ETFs into Buy, Hold, and Sell tiers."
    )

    col_etf_btn, col_etf_search = st.columns([1, 2])
    with col_etf_btn:
        if st.button("Refresh ETF Scan", use_container_width=True):
            st.cache_data.clear()
    with col_etf_search:
        search_etf = st.text_input(
            "Filter ETFs by Ticker or Name (optional)",
            placeholder="e.g., QQQ, SCHD, Semiconductor, Gold, Treasury",
        ).strip()

    with st.spinner("Scanning Notable ETFs (cached for 1 hour)..."):
        etf_df = scan_universe(list(NOTABLE_ETFS.keys()), name_map=NOTABLE_ETFS)

    if etf_df.empty:
        st.error("Unable to fetch ETF scan data right now. Please click 'Refresh ETF Scan' in a moment.")
    else:
        if search_etf:
            mask = (
                etf_df["Ticker"].str.contains(search_etf.upper(), na=False)
                | etf_df["Fund Name"].str.contains(search_etf, case=False, na=False)
            )
            etf_df = etf_df[mask]

        st.subheader("ETF Signal Distribution")
        e_cols = st.columns(7)
        for idx, sig_name in enumerate(SIGNAL_ORDER):
            count = int((etf_df["Signal"] == sig_name).sum())
            short_label = sig_name.replace("HOLD ", "HOLD\n")
            e_cols[idx].metric(short_label, f"{count}")

        st.markdown("---")

        for sig_name in SIGNAL_ORDER:
            bucket_etf_df = (
                etf_df[etf_df["Signal"] == sig_name]
                .sort_values(by="Score", ascending=False)
                .reset_index(drop=True)
            )
            count = len(bucket_etf_df)
            default_open = sig_name in ["STRONG BUY", "BUY (Accumulate)", "SELL / TRIM", "STRONG SELL"]

            with st.expander(f"{sig_name} — {count} ETFs", expanded=default_open):
                if bucket_etf_df.empty:
                    st.write("No ETFs currently fall into this category.")
                else:
                    st.dataframe(bucket_etf_df, use_container_width=True, hide_index=True)
