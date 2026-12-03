import datetime
import time
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock, Portfolio & ETF Pro Dashboard", layout="wide")
st.title("Stock Trend Analysis, Backtester, Portfolio & ETF Screener")

tab1, tab2, tab3, tab4 = st.tabs([
    "Part 1: Individual Stock & Backtest",
    "Part 2: Portfolio & Rebalancing",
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
    "VGT": "Vanguard Information Technology ETF",
    "XLK": "Technology Select Sector SPDR",
    "SMH": "VanEck Semiconductor ETF",
    "SOXX": "iShares Semiconductor ETF",
    "ARKK": "ARK Innovation ETF",
    "IGV": "iShares Expanded Tech-Software ETF",
    "CIBR": "First Trust NASDAQ Cybersecurity ETF",
    "XLF": "Financial Select Sector SPDR",
    "XLV": "Health Care Select Sector SPDR",
    "XLE": "Energy Select Sector SPDR",
    "XLI": "Industrial Select Sector SPDR",
    "XLY": "Consumer Discretionary Select Sector SPDR",
    "XLP": "Consumer Staples Select Sector SPDR",
    "XLU": "Utilities Select Sector SPDR",
    "XLB": "Materials Select Sector SPDR",
    "XLRE": "Real Estate Select Sector SPDR",
    "XLC": "Communication Services Select Sector SPDR",
    "KRE": "SPDR S&P Regional Banking ETF",
    "XBI": "SPDR S&P Biotech ETF",
    "ITA": "iShares U.S. Aerospace & Defense ETF",
    "VXUS": "Vanguard Total International Stock ETF",
    "VEA": "Vanguard FTSE Developed Markets ETF",
    "IEFA": "iShares Core MSCI EAFE ETF",
    "VWO": "Vanguard FTSE Emerging Markets ETF",
    "IEMG": "iShares Core MSCI Emerging Markets ETF",
    "FXI": "iShares China Large-Cap ETF",
    "EWJ": "iShares MSCI Japan ETF",
    "BND": "Vanguard Total Bond Market ETF",
    "AGG": "iShares Core U.S. Aggregate Bond ETF",
    "SGOV": "iShares 0-3 Month Treasury Bond ETF",
    "SHY": "iShares 1-3 Year Treasury Bond ETF",
    "IEF": "iShares 7-10 Year Treasury Bond ETF",
    "TLT": "iShares 20+ Year Treasury Bond ETF",
    "LQD": "iShares iBoxx Investment Grade Corp Bond",
    "HYG": "iShares iBoxx High Yield Corp Bond",
    "TIP": "iShares TIPS Bond ETF",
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
            "Consider scaling in with smaller tranches and using wider ATR stop-losses so normal intraday swings don't trigger premature exits."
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


def compute_wilder_rsi(close_series, period=14):
    """Vectorized/loop Wilder's 14-day RSI calculation."""
    delta = close_series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = pd.Series(np.nan, index=close_series.index)
    avg_loss = pd.Series(np.nan, index=close_series.index)
    avg_gain.iloc[period] = gain.iloc[1 : period + 1].mean()
    avg_loss.iloc[period] = loss.iloc[1 : period + 1].mean()

    for i in range(period + 1, len(close_series)):
        avg_gain.iloc[i] = (avg_gain.iloc[i - 1] * (period - 1) + gain.iloc[i]) / period
        avg_loss.iloc[i] = (avg_loss.iloc[i - 1] * (period - 1) + loss.iloc[i]) / period

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.mask((avg_loss == 0) & (avg_gain > 0), 100)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss > 0), 0)
    rsi = rsi.mask((avg_gain == 0) & (avg_loss == 0), 50)
    return rsi


def evaluate_indicators(df):
    """Computes technical + volume + ATR indicators, 7-tier signals, holding horizon, and actionable levels."""
    close = df["Close"].squeeze().dropna()
    has_volume = "Volume" in df.columns and not df["Volume"].dropna().empty
    has_hl = ("High" in df.columns) and ("Low" in df.columns)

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

    rsi = compute_wilder_rsi(close, 14)

    # ATR (14-Day Average True Range)
    if has_hl:
        high = df["High"].squeeze().reindex(close.index).ffill()
        low = df["Low"].squeeze().reindex(close.index).ffill()
        prev_close = close.shift(1)
        tr = pd.concat(
            [(high - low), (high - prev_close).abs(), (low - prev_close).abs()],
            axis=1,
        ).max(axis=1)
        atr14 = tr.rolling(14).mean()
    else:
        atr14 = close.diff().abs().rolling(14).mean()

    # Volume Indicators: RVOL & On-Balance Volume (OBV)
    if has_volume:
        vol = df["Volume"].squeeze().reindex(close.index).fillna(0)
        vol_ma20 = vol.rolling(20).mean()
        rvol = vol / vol_ma20.replace(0, np.nan)
        obv = (np.sign(close.diff()).fillna(0) * vol).cumsum()
        obv_ma20 = obv.rolling(20).mean()
        c_rvol = float(rvol.iloc[-1]) if not np.isnan(rvol.iloc[-1]) else 1.0
        obv_rising = float(obv.iloc[-1]) > float(obv_ma20.iloc[-1])
    else:
        vol = pd.Series(0, index=close.index)
        rvol = pd.Series(1.0, index=close.index)
        obv = pd.Series(0, index=close.index)
        obv_ma20 = pd.Series(0, index=close.index)
        c_rvol = 1.0
        obv_rising = True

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
    c_atr = float(atr14.iloc[-1]) if not np.isnan(atr14.iloc[-1]) else curr_price * 0.02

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

    # 6. Volume & OBV Confirmation
    if has_volume:
        day_up = curr_price >= float(close.iloc[-2])
        if c_rvol >= 1.3 and day_up and obv_rising:
            vol_sig, vol_score = f"High-Vol Accumulation ({c_rvol:.2f}x RVOL) (+0.5)", 0.5
        elif c_rvol >= 1.3 and not day_up and not obv_rising:
            vol_sig, vol_score = f"High-Vol Distribution ({c_rvol:.2f}x RVOL) (-0.5)", -0.5
        elif obv_rising:
            vol_sig, vol_score = f"OBV Rising / Normal Vol ({c_rvol:.2f}x) (+0.25)", 0.25
        else:
            vol_sig, vol_score = f"OBV Soft / Normal Vol ({c_rvol:.2f}x) (-0.25)", -0.25
    else:
        vol_sig, vol_score = "N/A", 0.0

    total_score = round(ma_score + cross_score + rsi_score + macd_score + bb_score + vol_score, 2)

    # ATR-Based Risk-Reward Levels (1.5:1 Reward-to-Risk Ratio)
    atr_stop = max(0.01, curr_price - (2.0 * c_atr))
    atr_target = curr_price + (3.0 * c_atr)
    pullback_entry = max(c_bb_low, min(c_ma20, curr_price - 0.5 * c_atr))

    if total_score >= 2.5:
        overall_signal = "STRONG BUY"
        horizon = "3–12 Months (Trend + Momentum + Volume Aligned)"
        short_action = f"Buy near ${curr_price:.2f} | Stop ${atr_stop:.2f} | Target ${atr_target:.2f}"
        action_plan = [
            f"**If you don't own it:** Enter near **${curr_price:.2f}** (or scale in on dips toward **${pullback_entry:.2f}**).",
            f"**If you already own it:** Hold and let winners run; add shares while price stays above MA20 (**${c_ma20:.2f}**).",
            f"**ATR Risk/Reward:** Set stop-loss at **${atr_stop:.2f}** (-2×ATR) and initial target at **${atr_target:.2f}** (+3×ATR).",
        ]
    elif total_score >= 1.0:
        overall_signal = "BUY (Accumulate)"
        horizon = "2–8 Weeks (Early Uptrend / Momentum Build)"
        short_action = f"Scale in ${pullback_entry:.2f}–${curr_price:.2f} | Stop ${atr_stop:.2f}"
        action_plan = [
            f"**If you don't own it:** Dollar-cost average (buy 50% near **${curr_price:.2f}**, 50% on a pullback to **${pullback_entry:.2f}**).",
            f"**If you already own it:** Hold existing shares; momentum favors upside while MACD stays above its signal line.",
            f"**ATR Risk/Reward:** Protect downside with a stop at **${atr_stop:.2f}** and watch **${atr_target:.2f}** as upside target.",
        ]
    elif total_score <= -2.5:
        overall_signal = "STRONG SELL"
        horizon = "Exit / Stay Out 3–12 Months"
        short_action = f"Exit near ${curr_price:.2f}; wait to reclaim ${c_ma20:.2f}"
        action_plan = [
            f"**If you own it:** Exit or significantly reduce position near **${curr_price:.2f}**—trend, momentum, and volume are bearish.",
            f"**If you don't own it:** Avoid catching a falling knife. Wait until price reclaims **${c_ma20:.2f}** (MA20) or RSI drops below 30.",
            f"**Re-entry Watch:** Look for base-building near lower Bollinger support around **${c_bb_low:.2f}**.",
        ]
    elif total_score <= -1.0:
        overall_signal = "SELL / TRIM"
        horizon = "2–6 Weeks (Bearish Momentum / Overextended)"
        short_action = f"Trim profits; trail stop below ${c_ma20:.2f}"
        action_plan = [
            f"**If you own it:** Take partial profits or tighten stop-losses just below **${c_ma20:.2f}** (MA20).",
            f"**If you don't own it:** Stay patient on the sidelines; better risk/reward entry is likely near **${c_bb_low:.2f}**.",
            f"**Upgrade Trigger:** Signal improves to Hold/Buy if price closes back above **${max(c_ma20, c_ma50):.2f}**.",
        ]
    else:
        if total_score > 0:
            overall_signal = "HOLD (Bullish Lean)"
            lean_note = "Underlying trend and OBV are constructive, but price is mid-range without a breakout trigger."
            short_action = f"Hold; buy dip ${pullback_entry:.2f} or breakout > ${c_bb_up:.2f}"
        elif total_score < 0:
            overall_signal = "HOLD (Bearish Lean)"
            lean_note = "Momentum is softening, though not yet in a confirmed breakdown."
            short_action = f"Hold cautiously; stop below ${atr_stop:.2f}"
        else:
            overall_signal = "HOLD (Consolidating)"
            lean_note = "Indicators are evenly balanced—asset is trading sideways in a range."
            short_action = f"Hold range (${pullback_entry:.2f}–${c_bb_up:.2f}); await breakout"

        horizon = "1–4 Weeks (Range-Bound / Awaiting Breakout)"
        action_plan = [
            f"**Why Hold:** {lean_note}",
            f"**If you own it:** Keep holding—no urgent sell trigger yet. Place an ATR protective stop at **${atr_stop:.2f}**.",
            f"**If you want to buy:** Don't chase at **${curr_price:.2f}**. Set a limit buy near **${pullback_entry:.2f}**, OR wait for a high-volume breakout above **${c_bb_up:.2f}**.",
        ]

    breakdown = [
        {"Indicator": "Short-Term Trend (Price vs MA20/MA50)", "Current Reading": f"${curr_price:.2f} vs ${c_ma20:.2f} / ${c_ma50:.2f}", "Signal": ma_sig, "Horizon": "1–3 Months"},
        {"Indicator": "Long-Term Cross (MA50 vs MA100)", "Current Reading": f"MA50: ${c_ma50:.2f} vs MA100: ${c_ma100:.2f}", "Signal": cross_sig, "Horizon": "3–12+ Months"},
        {"Indicator": "MACD (12, 26, 9)", "Current Reading": f"MACD: {c_macd:.2f} | Sig: {c_macd_sig:.2f}", "Signal": macd_sig_label, "Horizon": "2–6 Weeks"},
        {"Indicator": "14-Day RSI", "Current Reading": f"{c_rsi:.2f}", "Signal": rsi_sig, "Horizon": "1–2 Weeks"},
        {"Indicator": "Bollinger Bands (20, 2)", "Current Reading": f"${c_bb_low:.2f} – ${c_bb_up:.2f}", "Signal": bb_sig, "Horizon": "3–10 Days"},
        {"Indicator": "Volume & OBV Confirmation", "Current Reading": f"RVOL: {c_rvol:.2f}x | OBV {'Up' if obv_rising else 'Down'}", "Signal": vol_sig, "Horizon": "Breakout Filter"},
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
        "volume": vol,
        "rvol": rvol,
        "obv": obv,
        "obv_ma20": obv_ma20,
    }

    metrics_dict = {
        "price": curr_price,
        "rsi": c_rsi,
        "ma20": c_ma20,
        "ma50": c_ma50,
        "atr": c_atr,
        "atr_stop": atr_stop,
        "atr_target": atr_target,
        "rvol": c_rvol,
        "vol_pct": latest_vol_pct,
        "vol_regime": vol_regime,
        "vol_short": vol_short,
        "vol_detailed": vol_detailed,
        "short_action": short_action,
    }

    return overall_signal, total_score, horizon, action_plan, breakdown, series_dict, metrics_dict


def run_strategy_backtest(close_series, window_days):
    """Vectorized historical backtest of the multi-indicator composite score over the selected window."""
    df = pd.DataFrame({"Close": close_series})
    ma20 = df["Close"].rolling(20).mean()
    ma50 = df["Close"].rolling(50).mean()
    ma100 = df["Close"].rolling(100).mean()

    bb_std = df["Close"].rolling(20).std()
    bb_upper = ma20 + 2 * bb_std
    bb_lower = ma20 - 2 * bb_std

    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    macd = ema12 - ema26
    macd_sig = macd.ewm(span=9, adjust=False).mean()
    macd_hist = macd - macd_sig

    rsi = compute_wilder_rsi(df["Close"], 14)

    # Vectorized daily score
    score = pd.Series(0.0, index=df.index)
    score += np.where((df["Close"] > ma20) & (ma20 > ma50), 1.0, np.where((df["Close"] < ma20) & (ma20 < ma50), -1.0, 0.0))
    score += np.where(ma50 > ma100, 1.0, np.where(ma50 < ma100, -1.0, 0.0))
    score += np.where(rsi < 30, 2.0, np.where(rsi > 70, -2.0, np.where(rsi >= 55, 0.5, np.where(rsi <= 45, -0.5, 0.0))))
    score += np.where((macd > macd_sig) & (macd_hist > macd_hist.shift(1)), 1.0, np.where(macd > macd_sig, 0.5, np.where((macd < macd_sig) & (macd_hist < macd_hist.shift(1)), -1.0, -0.5)))
    bb_pct = (df["Close"] - bb_lower) / (bb_upper - bb_lower).replace(0, np.nan)
    score += np.where(bb_pct <= 0.15, 1.0, np.where(bb_pct >= 0.85, -1.0, 0.0))

    # Slice to backtest window (after MA100 warmup)
    bt_close = df["Close"].iloc[100:].iloc[-window_days:]
    bt_score = score.iloc[100:].iloc[-window_days:]

    position = 0
    positions = []
    buy_dates, buy_prices = [], []
    sell_dates, sell_prices = [], []
    trade_returns = []
    entry_price = 0.0

    for dt, px, sc in zip(bt_close.index, bt_close.values, bt_score.values):
        if position == 0 and sc >= 1.5:
            position = 1
            entry_price = px
            buy_dates.append(dt)
            buy_prices.append(px)
        elif position == 1 and sc <= -1.0:
            position = 0
            trade_returns.append((px / entry_price) - 1.0)
            sell_dates.append(dt)
            sell_prices.append(px)
        positions.append(position)

    # Close open position at end for stats if active
    if position == 1 and entry_price > 0:
        trade_returns.append((bt_close.iloc[-1] / entry_price) - 1.0)

    pos_series = pd.Series(positions, index=bt_close.index).shift(1).fillna(0)
    asset_ret = bt_close.pct_change().fillna(0)
    strat_ret = asset_ret * pos_series

    strat_cum = (1 + strat_ret).cumprod()
    bh_cum = (1 + asset_ret).cumprod()

    strat_total_pct = (strat_cum.iloc[-1] - 1) * 100
    bh_total_pct = (bh_cum.iloc[-1] - 1) * 100
    win_rate = (sum(1 for r in trade_returns if r > 0) / len(trade_returns) * 100) if trade_returns else 0.0

    return {
        "bt_close": bt_close,
        "strat_cum": strat_cum,
        "bh_cum": bh_cum,
        "strat_total_pct": strat_total_pct,
        "bh_total_pct": bh_total_pct,
        "num_trades": len(trade_returns),
        "win_rate": win_rate,
        "buy_dates": buy_dates,
        "buy_prices": buy_prices,
        "sell_dates": sell_dates,
        "sell_prices": sell_prices,
    }


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_fundamentals_and_earnings(ticker_symbol):
    """Fetches next earnings date and key fundamental valuation metrics safely."""
    t_obj = yf.Ticker(ticker_symbol)
    earnings_str = "N/A"
    days_to_earnings = None

    try:
        cal = t_obj.calendar
        if isinstance(cal, dict) and "Earnings Date" in cal and len(cal["Earnings Date"]) > 0:
            next_ed = pd.to_datetime(cal["Earnings Date"][0]).date()
            earnings_str = next_ed.strftime("%Y-%m-%d")
            days_to_earnings = (next_ed - datetime.date.today()).days
    except Exception:
        pass

    info = {}
    try:
        info = t_obj.info or {}
    except Exception:
        info = {}

    return {
        "name": info.get("shortName", ticker_symbol),
        "sector": info.get("sector", "N/A"),
        "trailing_pe": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "target_price": info.get("targetMeanPrice"),
        "week52_high": info.get("fiftyTwoWeekHigh"),
        "week52_low": info.get("fiftyTwoWeekLow"),
        "div_yield": info.get("dividendYield"),
        "earnings_date": earnings_str,
        "days_to_earnings": days_to_earnings,
    }


@st.cache_data(ttl=3600, show_spinner=False)
def scan_universe(tickers, name_map=None):
    """Downloads 6mo OHLCV data in chunks and evaluates all tickers."""
    chunk_size = 50
    close_frames = []
    vol_frames = []

    for i in range(0, len(tickers), chunk_size):
        batch = tickers[i : i + chunk_size]
        raw = yf.download(
            batch, period="6mo", auto_adjust=True, progress=False, threads=True
        )
        if not raw.empty:
            if isinstance(raw.columns, pd.MultiIndex):
                close_frames.append(raw["Close"])
                if "Volume" in raw.columns.get_level_values(0):
                    vol_frames.append(raw["Volume"])
            else:
                close_frames.append(raw[["Close"]].rename(columns={"Close": batch[0]}))
                if "Volume" in raw.columns:
                    vol_frames.append(raw[["Volume"]].rename(columns={"Volume": batch[0]}))
        time.sleep(0.4)

    if not close_frames:
        return pd.DataFrame()

    combined_close = pd.concat(close_frames, axis=1)
    combined_close = combined_close.loc[:, ~combined_close.columns.duplicated()]

    combined_vol = pd.concat(vol_frames, axis=1) if vol_frames else pd.DataFrame()
    if not combined_vol.empty:
        combined_vol = combined_vol.loc[:, ~combined_vol.columns.duplicated()]

    results = []
    for t in tickers:
        if t in combined_close.columns:
            s_close = combined_close[t].dropna()
            if len(s_close) >= 101:
                try:
                    t_df = pd.DataFrame({"Close": s_close})
                    if not combined_vol.empty and t in combined_vol.columns:
                        t_df["Volume"] = combined_vol[t].reindex(s_close.index).fillna(0)

                    sig, score, hor, _, _, _, m = evaluate_indicators(t_df)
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
                        "RVOL": f"{m['rvol']:.2f}x",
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
    ticker = st.sidebar.text_input("Enter Stock Ticker", value="BAC").upper().strip()
    lookback = st.sidebar.selectbox(
        "Chart & Backtest Window", ["6mo", "1y", "2y", "5y"], index=1
    )

    st.sidebar.subheader("Position Sizing & Risk Calculator")
    account_size = st.sidebar.number_input("Account Size ($)", min_value=500, value=25000, step=1000)
    risk_pct = st.sidebar.slider("Max Risk per Trade (%)", min_value=0.5, max_value=5.0, value=1.0, step=0.5)

    hist_data = yf.download(ticker, period="5y", auto_adjust=True, progress=False)

    if hist_data.empty or len(hist_data) < 105:
        st.error("Not enough historical data found. Please check the ticker symbol.")
    else:
        if isinstance(hist_data.columns, pd.MultiIndex):
            hist_data.columns = hist_data.columns.get_level_values(0)

        fund = fetch_fundamentals_and_earnings(ticker)
        st.header(f"Individual Stock Analysis: {fund['name']} ({ticker})")

        # Earnings Date Guardrail Banner
        d_earn = fund["days_to_earnings"]
        if d_earn is not None and 0 <= d_earn <= 14:
            st.error(
                f"**Earnings Event Guardrail:** {ticker} reports earnings in **{d_earn} day(s)** ({fund['earnings_date']}). "
                "Expect elevated gap risk—consider waiting until after the report or reducing position size."
            )
        elif fund["earnings_date"] != "N/A":
            st.caption(f"Sector: **{fund['sector']}** | Next Scheduled Earnings: **{fund['earnings_date']}**")

        overall_signal, total_score, horizon, action_plan, breakdown, s, m = evaluate_indicators(hist_data)

        window_days = {"6mo": 126, "1y": 252, "2y": 504, "5y": len(hist_data)}[lookback]
        w_slice = slice(-window_days, None)

        # Trading Signal & Action Plan
        st.subheader("Trading Signal & Action Plan")
        action_bullets = "\n".join([f"- {step}" for step in action_plan])
        banner_msg = (
            f"### Signal: **{overall_signal}** (Composite Score: {total_score:+.2f} / 6.0)\n"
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

        # ATR Risk-Reward & Position Sizing Card
        st.subheader("ATR Risk-Reward & Position Size Calculator")
        risk_dollars = account_size * (risk_pct / 100.0)
        stop_dist = max(0.01, m["price"] - m["atr_stop"])
        rec_shares = int(risk_dollars // stop_dist)
        position_cost = rec_shares * m["price"]

        r_col1, r_col2, r_col3, r_col4, r_col5 = st.columns(5)
        r_col1.metric("14-Day ATR", f"${m['atr']:.2f}")
        r_col2.metric("ATR Stop-Loss (-2x)", f"${m['atr_stop']:.2f}", f"-${stop_dist:.2f}/sh", delta_color="inverse")
        r_col3.metric("ATR Profit Target (+3x)", f"${m['atr_target']:.2f}", f"+${m['atr_target'] - m['price']:.2f}/sh")
        r_col4.metric(f"Max Shares ({risk_pct}% Risk)", f"{rec_shares:,} sh")
        r_col5.metric("Est. Position Value", f"${position_cost:,.2f}")

        # Fundamentals & Valuation Snapshot
        st.subheader("Fundamental Valuation & Wall Street Consensus")
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        f_col1.metric("Trailing P/E", f"{fund['trailing_pe']:.1f}x" if fund["trailing_pe"] else "N/A")
        f_col2.metric("Forward P/E", f"{fund['forward_pe']:.1f}x" if fund["forward_pe"] else "N/A")
        if fund["target_price"]:
            upside = ((fund["target_price"] / m["price"]) - 1) * 100
            f_col3.metric("Analyst Mean Target", f"${fund['target_price']:.2f}", f"{upside:+.1f}% upside")
        else:
            f_col3.metric("Analyst Mean Target", "N/A")
        if fund["week52_low"] and fund["week52_high"]:
            f_col4.metric("52-Week Range", f"${fund['week52_low']:.2f} – ${fund['week52_high']:.2f}")
        else:
            f_col4.metric("52-Week Range", "N/A")

        # Technical & Volatility KPIs
        st.subheader("Technical & Volatility Snapshot")
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("Current Price", f"${m['price']:.2f}")
        col2.metric("Latest RSI (14)", f"{m['rsi']:.2f}")
        col3.metric("Relative Vol (RVOL)", f"{m['rvol']:.2f}x")
        col4.metric("20-Day Ann. Vol", f"{m['vol_pct']:.2f}%")
        col5.metric("Volatility Regime", m["vol_regime"].split(" (")[0])

        st.warning(f"**What Volatility Signifies for {ticker}:** {m['vol_detailed']}")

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

        # Chart 2: MACD, RSI & Volume Subplots
        st.subheader("Momentum & Volume Confirmation: MACD, RSI & Volume")
        fig2, axes = plt.subplots(
            3, 1, figsize=(12, 9), sharex=True, gridspec_kw={"height_ratios": [1, 1, 0.8]}
        )

        axes[0].plot(s["macd"].iloc[w_slice], label="MACD (12, 26)", color="blue")
        axes[0].plot(s["macd_signal"].iloc[w_slice], label="Signal Line (9)", color="orange")
        hist_vals = s["macd_hist"].iloc[w_slice]
        colors = ["green" if v >= 0 else "red" for v in hist_vals]
        axes[0].bar(hist_vals.index, hist_vals, color=colors, alpha=0.4, label="Histogram")
        axes[0].axhline(0, color="gray", linestyle=":")
        axes[0].set_ylabel("MACD")
        axes[0].set_title(f"{ticker} MACD, RSI & Trading Volume")
        axes[0].legend(loc="upper left")

        axes[1].plot(s["rsi"].iloc[w_slice], label="RSI (14)", color="purple")
        axes[1].axhline(70, color="red", linestyle="--", label="Overbought (70)")
        axes[1].axhline(30, color="green", linestyle="--", label="Oversold (30)")
        axes[1].set_ylim(0, 100)
        axes[1].set_ylabel("RSI")
        axes[1].legend(loc="upper left")

        vol_slice = s["volume"].iloc[w_slice]
        axes[2].bar(vol_slice.index, vol_slice / 1e6, color="steelblue", alpha=0.6, label="Daily Volume (Millions)")
        axes[2].plot((vol_slice.rolling(20).mean()) / 1e6, color="darkred", linestyle="--", label="20-Day Avg Vol")
        axes[2].set_ylabel("Volume (M)")
        axes[2].set_xlabel("Date")
        axes[2].legend(loc="upper left")

        plt.tight_layout()
        st.pyplot(fig2)

        # Chart 3: Historical Strategy Backtester
        st.subheader(f"Historical Strategy Backtest ({lookback} Window)")
        st.caption("Simulates entering Long when Composite Score >= +1.5 and exiting to Cash when Composite Score <= -1.0.")
        bt = run_strategy_backtest(s["close"], window_days)

        b_col1, b_col2, b_col3, b_col4 = st.columns(4)
        b_col1.metric("Strategy Return", f"{bt['strat_total_pct']:+.2f}%")
        b_col2.metric("Buy & Hold Return", f"{bt['bh_total_pct']:+.2f}%")
        b_col3.metric("Completed Trades", f"{bt['num_trades']}")
        b_col4.metric("Trade Win Rate", f"{bt['win_rate']:.1f}%")

        fig_bt, ax_bt = plt.subplots(figsize=(12, 4.5))
        ax_bt.plot(bt["strat_cum"] * 100, label="Indicator Strategy Growth ($100 base)", linewidth=2, color="green")
        ax_bt.plot(bt["bh_cum"] * 100, label="Buy & Hold Growth ($100 base)", linestyle="--", color="gray")
        ax_bt.set_ylabel("Growth of $100")
        ax_bt.set_xlabel("Date")
        ax_bt.set_title(f"{ticker} Strategy Backtest vs. Buy & Hold")
        ax_bt.legend(loc="upper left")
        ax_bt.grid(True, linestyle="--", alpha=0.5)
        st.pyplot(fig_bt)

        # Chart 4: Annualized Volatility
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
    st.header("Portfolio Performance, Correlation & Rebalancing")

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

        col_left, col_right = st.columns([1, 1.2])

        with col_left:
            st.subheader("Portfolio Allocation")
            fig_p2, ax_p2 = plt.subplots(figsize=(6, 4.5))
            ax_p2.pie(weights, labels=tickers_list, autopct="%1.1f%%", startangle=90)
            ax_p2.axis("equal")
            st.pyplot(fig_p2)

        with col_right:
            st.subheader("Asset Correlation Matrix (Diversification Check)")
            corr_matrix = port_daily_returns.corr()
            fig_corr, ax_corr = plt.subplots(figsize=(6, 4.5))
            cax = ax_corr.imshow(corr_matrix, cmap="RdYlGn_r", vmin=-1, vmax=1)
            fig_corr.colorbar(cax)
            ax_corr.set_xticks(range(len(tickers_list)))
            ax_corr.set_yticks(range(len(tickers_list)))
            ax_corr.set_xticklabels(tickers_list)
            ax_corr.set_yticklabels(tickers_list)
            for row_i in range(len(tickers_list)):
                for col_j in range(len(tickers_list)):
                    ax_corr.text(
                        col_j,
                        row_i,
                        f"{corr_matrix.iloc[row_i, col_j]:.2f}",
                        ha="center",
                        va="center",
                        color="black",
                        fontsize=10,
                    )
            ax_corr.set_title("Daily Return Correlations (1.0 = Move Together)")
            st.pyplot(fig_corr)

        # Signal-Weighted Rebalancing & Actionable Guidance Table
        st.subheader("Individual Stock Signals & Signal-Weighted Rebalancing")
        indiv_total_ret = (port_prices.iloc[-1] / port_prices.iloc[0] - 1) * 100
        indiv_ann_vol = port_daily_returns.std() * np.sqrt(252) * 100

        signals = []
        scores = []
        horizons = []
        next_steps = []
        for t in tickers_list:
            t_df = pd.DataFrame({"Close": port_prices[t]})
            if len(t_df) >= 105:
                sig, sc, hor, _, _, _, m = evaluate_indicators(t_df)
                signals.append(sig)
                scores.append(sc)
                horizons.append(hor)
                next_steps.append(m["short_action"])
            else:
                signals.append("HOLD")
                scores.append(0.0)
                horizons.append("Need >105 trading days")
                next_steps.append("Extend start date further back for full MA100 signal.")

        # Tilt target weights based on composite technical score
        raw_tilts = np.array([max(0.05, w * (1 + 0.15 * sc)) for w, sc in zip(weights, scores)])
        suggested_weights = (raw_tilts / raw_tilts.sum()) * 100
        weight_diff = suggested_weights - (weights * 100)

        summary_df = pd.DataFrame({
            "Current Wt (%)": (weights * 100).round(1),
            "Suggested Wt (%)": suggested_weights.round(1),
            "Rebalance Shift": [f"{d:+.1f}%" for d in weight_diff],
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
        "Scans the top 250 S&P 500 stocks across trend, momentum, Bollinger Bands, and relative volume, classifying them into Buy/Hold/Sell tiers with volatility interpretations."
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
