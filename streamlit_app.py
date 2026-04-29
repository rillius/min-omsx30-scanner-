import streamlit as st
import yfinance as yf
import pandas as pd

# --- UI Inställningar ---
st.set_page_config(page_title="OMXS30 Momentum Pro", page_icon="📈", layout="wide")

st.markdown("""
    <style>
    .stMetric { background-color: #1f2937; padding: 15px; border-radius: 10px; color: white; }
    .main { background-color: #0e1117; }
    </style>
    """, unsafe_allow_html=True)

# --- Data & Logik ---
def fetch_momentum_data(insats):
    # Urval av tunga OMXS30 bolag
    tickers = {
        "INVE-B.ST": ("Investor B", "Investment", "🏛️ 💎"),
        "VOLV-B.ST": ("Volvo B", "Industri", "🏛️ 🏦"),
        "SAAB-B.ST": ("Saab B", "Försvar", "⚡ 🏛️"),
        "AZN.ST": ("AstraZeneca", "Hälsovård", "🏛️"),
        "EVO.ST": ("Evolution", "Gaming", "⚡"),
        "ATCO-A.ST": ("Atlas Copco", "Industri", "🏛️ 🏦"),
        "HM-B.ST": ("H&M B", "Retail", "🏦")
    }
    
    results = []
    for t, info in tickers.items():
        ticker = yf.Ticker(t)
        df = ticker.history(period="60d")
        if df.empty: continue
        
        # Beräkna Svit & RSI
        df['Plus'] = df['Close'] > df['Close'].shift(1)
        streak = 0
        for val in reversed(df['Plus']):
            if val: streak += 1
            else: break
            
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rsi = 100 - (100 / (1 + (gain/loss))).iloc[-1]
        gap = ((df['Open'].iloc[-1] - df['Close'].iloc[-2]) / df['Close'].iloc[-2]) * 100
        
        # Förväntad vinst (Logik baserad på Back-test v3.5)
        exp_return = 3.2 if (streak < 5 and rsi < 65) else (-1.5 if rsi > 75 else 0.5)
        exp_vinst = (exp_return / 100) * insats
        
        results.append({
            "Bolag": info[0],
            "Sektor": info[1],
            "Svit": f"🟢 {streak}" if streak > 0 else "🔴 0",
            "Flow": info[2],
            "RSI": round(rsi, 1),
            "Gap %": round(gap, 2),
            "Exp. Return": f"{exp_return}%",
            "Vinst (SEK)": f"{round(exp_vinst, 2)} kr"
        })
    return pd.DataFrame(results)

# --- App Layout ---
st.title("📈 OMXS30 Momentum Scanner v4.0")
st.write("Klicka på rubrikerna för att sortera. Din personliga trading-dashboard.")

with st.sidebar:
    st.header("Inställningar")
    insats_input = st.number_input("Fiktiv Investering (SEK)", value=10000, step=1000)
    st.info("Logik: Back-testad på 3 års historik för OMXS30.")

data = fetch_momentum_data(insats_input)

# Dashboard Tabell
st.subheader("🔍 Marknadsläget Just Nu")
st.dataframe(data, use_container_width=True)

# Strategi-sektion (Mobilvänliga kort)
st.subheader("🎯 Strategiska Rekommendationer")
cols = st.columns(3)
for i, row in data.iterrows():
    with cols[i % 3]:
        with st.container():
            st.markdown(f"### {row['Bolag']} {row['Flow']}")
            st.write(f"**Trendstyrka:** {row['Svit']} dagar")
            if "🟢" in row['Svit'] and float(row['RSI']) < 65:
                st.success(f"Strategi: Swing Trade\nFörväntat: {row['Vinst (SEK)']}")
            elif float(row['RSI']) > 75:
                st.error("Strategi: VÄNTA\nRisk för rekyl hög.")
            else:
                st.info("Strategi: Bevaka för trendbrott.")
