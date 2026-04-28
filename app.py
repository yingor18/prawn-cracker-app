import streamlit as st
import pandas as pd
import os
from datetime import datetime

# ── Config ──────────────────────────────────────────────────────────────────
PRICE_PER_UNIT = 10          # ← change this to update price everywhere
CSV_FILE       = "sales.csv"
APP_NAME_EN    = "Giant Prawn Cracker"
APP_NAME_ZH    = "海老化石燒餅"

# ── Page setup ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title=APP_NAME_EN,
    page_icon="🦐",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* ---- Google Font ---- */
  @import url('https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@400;700;900&family=Space+Mono:wght@400;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'Space Mono', monospace;
    background-color: #1a0a00;
    color: #f5e6c8;
  }

  /* ---- Header ---- */
  .header-block {
    background: linear-gradient(135deg, #c0392b 0%, #922b21 50%, #7b241c 100%);
    border-radius: 16px;
    padding: 20px 24px 16px;
    margin-bottom: 20px;
    text-align: center;
    border: 2px solid #e74c3c;
    box-shadow: 0 4px 20px rgba(231,76,60,0.4);
  }
  .header-block h1 {
    font-family: 'Noto Serif TC', serif;
    font-size: 2rem;
    font-weight: 900;
    color: #ffd700;
    margin: 0;
    letter-spacing: 2px;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.6);
  }
  .header-block .subtitle {
    font-size: 0.8rem;
    color: #f5c6aa;
    margin-top: 4px;
    letter-spacing: 3px;
    text-transform: uppercase;
  }
  .header-block .emoji-row {
    font-size: 1.8rem;
    margin-bottom: 6px;
  }

  /* ---- Quantity display ---- */
  .qty-display {
    background: #2c1500;
    border: 2px solid #c0392b;
    border-radius: 12px;
    padding: 18px 0;
    text-align: center;
    margin: 4px 0;
  }
  .qty-display .qty-num {
    font-family: 'Space Mono', monospace;
    font-size: 3.5rem;
    font-weight: 700;
    color: #ffd700;
    line-height: 1;
  }
  .qty-display .qty-label {
    font-size: 0.7rem;
    color: #c9a87c;
    letter-spacing: 2px;
    margin-top: 4px;
  }

  /* ---- Total display ---- */
  .total-display {
    background: linear-gradient(135deg, #1a3a1a, #0d2b0d);
    border: 2px solid #27ae60;
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    margin: 12px 0;
  }
  .total-display .total-num {
    font-family: 'Space Mono', monospace;
    font-size: 2.8rem;
    font-weight: 700;
    color: #2ecc71;
  }
  .total-display .total-label {
    font-size: 0.7rem;
    color: #7dcea0;
    letter-spacing: 2px;
  }

  /* ---- Stat cards ---- */
  .stat-card {
    background: #2c1500;
    border-radius: 12px;
    padding: 16px 12px;
    text-align: center;
    border: 1px solid #6e3010;
  }
  .stat-card .stat-value {
    font-size: 1.7rem;
    font-weight: 700;
    color: #ffd700;
    line-height: 1.1;
  }
  .stat-card .stat-label {
    font-size: 0.62rem;
    color: #c9a87c;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-top: 4px;
  }

  /* ---- Section heading ---- */
  .section-heading {
    font-family: 'Noto Serif TC', serif;
    font-size: 1rem;
    color: #ffd700;
    letter-spacing: 3px;
    text-transform: uppercase;
    border-bottom: 1px solid #6e3010;
    padding-bottom: 6px;
    margin: 20px 0 12px;
  }

  /* ---- Streamlit button overrides ---- */
  .stButton > button {
    border-radius: 12px !important;
    font-family: 'Space Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 1.6rem !important;
    height: 72px !important;
    border: none !important;
    transition: transform 0.1s, box-shadow 0.1s !important;
  }
  .stButton > button:active {
    transform: scale(0.96) !important;
  }

  /* Submit button */
  div[data-testid="stButton"]:has(button[kind="primary"]) > button {
    background: linear-gradient(135deg, #c0392b, #922b21) !important;
    color: #ffd700 !important;
    font-size: 1.1rem !important;
    height: 64px !important;
    width: 100% !important;
    letter-spacing: 2px !important;
    box-shadow: 0 4px 15px rgba(192,57,43,0.5) !important;
    border: 2px solid #e74c3c !important;
  }

  /* ---- Radio buttons ---- */
  .stRadio > div {
    gap: 12px;
  }
  .stRadio label {
    background: #2c1500 !important;
    border: 1px solid #6e3010 !important;
    border-radius: 10px !important;
    padding: 10px 16px !important;
    font-size: 0.85rem !important;
    cursor: pointer !important;
  }

  /* ---- Dataframe ---- */
  .stDataFrame { border-radius: 10px; overflow: hidden; }

  /* ---- Toast / success ---- */
  .success-banner {
    background: linear-gradient(135deg, #1e8449, #145a32);
    border: 1px solid #27ae60;
    border-radius: 12px;
    padding: 14px 18px;
    text-align: center;
    color: #a9dfbf;
    font-size: 0.9rem;
    margin: 10px 0;
  }

  /* hide Streamlit chrome */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 1rem; padding-bottom: 2rem; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
def load_data() -> pd.DataFrame:
    if os.path.exists(CSV_FILE):
        return pd.read_csv(CSV_FILE)
    return pd.DataFrame(columns=["Timestamp", "Quantity", "Total", "Payment"])

def save_order(qty: int, payment: str):
    total = qty * PRICE_PER_UNIT
    ts    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row   = pd.DataFrame([[ts, qty, total, payment]],
                         columns=["Timestamp", "Quantity", "Total", "Payment"])
    if os.path.exists(CSV_FILE):
        row.to_csv(CSV_FILE, mode="a", header=False, index=False)
    else:
        row.to_csv(CSV_FILE, index=False)

# ── Session state ─────────────────────────────────────────────────────────────
if "qty"         not in st.session_state: st.session_state.qty         = 1
if "show_ok"     not in st.session_state: st.session_state.show_ok     = False
if "active_view" not in st.session_state: st.session_state.active_view = "order"

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="header-block">
  <div class="emoji-row">🦐🍘🦐</div>
  <h1>{APP_NAME_ZH}</h1>
  <div class="subtitle">{APP_NAME_EN}</div>
</div>
""", unsafe_allow_html=True)

# ── View toggle ───────────────────────────────────────────────────────────────
col_t1, col_t2 = st.columns(2)
with col_t1:
    if st.button("🛒  ORDER", use_container_width=True):
        st.session_state.active_view = "order"
        st.session_state.show_ok     = False
with col_t2:
    if st.button("📊  SALES", use_container_width=True):
        st.session_state.active_view = "admin"
        st.session_state.show_ok     = False

# ════════════════════════════════════════════════════════════════════════════════
#  ORDER VIEW
# ════════════════════════════════════════════════════════════════════════════════
if st.session_state.active_view == "order":

    st.markdown('<div class="section-heading">Quantity</div>', unsafe_allow_html=True)

    col_minus, col_qty, col_plus = st.columns([1, 1, 1])

    with col_minus:
        if st.button("➖", use_container_width=True):
            if st.session_state.qty > 1:
                st.session_state.qty -= 1
                st.session_state.show_ok = False

    with col_qty:
        st.markdown(f"""
        <div class="qty-display">
          <div class="qty-num">{st.session_state.qty}</div>
          <div class="qty-label">bags</div>
        </div>""", unsafe_allow_html=True)

    with col_plus:
        if st.button("➕", use_container_width=True):
            st.session_state.qty += 1
            st.session_state.show_ok = False

    # Total
    total = st.session_state.qty * PRICE_PER_UNIT
    st.markdown(f"""
    <div class="total-display">
      <div class="total-label">TOTAL</div>
      <div class="total-num">${total}</div>
      <div class="total-label">${PRICE_PER_UNIT} × {st.session_state.qty}</div>
    </div>""", unsafe_allow_html=True)

    # Payment method
    st.markdown('<div class="section-heading">Payment Method</div>', unsafe_allow_html=True)
    payment = st.radio(
        label="payment",
        options=["💵  Cash", "📱  Square / E-transfer"],
        horizontal=True,
        label_visibility="collapsed",
    )

    st.write("")  # spacer

    # Submit
    if st.button("✅  SUBMIT ORDER", type="primary", use_container_width=True):
        save_order(st.session_state.qty, payment.strip())
        st.session_state.show_ok = True
        st.session_state.qty     = 1          # reset

    if st.session_state.show_ok:
        st.markdown("""
        <div class="success-banner">
          🎉 Order saved! Ready for the next customer.
        </div>""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════════
#  ADMIN / SALES VIEW
# ════════════════════════════════════════════════════════════════════════════════
else:
    df = load_data()

    st.markdown('<div class="section-heading">Today\'s Summary</div>', unsafe_allow_html=True)

    if df.empty:
        st.info("No sales recorded yet. Go take some orders! 🦐")
    else:
        df["Total"] = pd.to_numeric(df["Total"], errors="coerce").fillna(0)

        grand_total  = df["Total"].sum()
        total_qty    = df["Quantity"].sum()
        cash_total   = df[df["Payment"].str.contains("Cash",     na=False)]["Total"].sum()
        square_total = df[df["Payment"].str.contains("Square|E-transfer", na=False)]["Total"].sum()

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""
            <div class="stat-card">
              <div class="stat-value">${grand_total:,.0f}</div>
              <div class="stat-label">Grand Total</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="stat-card">
              <div class="stat-value">{total_qty}</div>
              <div class="stat-label">Bags Sold</div>
            </div>""", unsafe_allow_html=True)

        st.write("")
        c3, c4 = st.columns(2)
        with c3:
            st.markdown(f"""
            <div class="stat-card">
              <div class="stat-value">${cash_total:,.0f}</div>
              <div class="stat-label">💵 Cash</div>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class="stat-card">
              <div class="stat-value">${square_total:,.0f}</div>
              <div class="stat-label">📱 Square / E-Transfer</div>
            </div>""", unsafe_allow_html=True)

        # Last 10 transactions
        st.markdown('<div class="section-heading">Last 10 Transactions</div>', unsafe_allow_html=True)
        recent = df.tail(10).iloc[::-1].copy()
        recent["Total"] = recent["Total"].apply(lambda x: f"${x:.0f}")
        st.dataframe(
            recent[["Timestamp", "Quantity", "Total", "Payment"]],
            use_container_width=True,
            hide_index=True,
        )

    # Download CSV
    st.markdown('<div class="section-heading">Data Export</div>', unsafe_allow_html=True)
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, "rb") as f:
            st.download_button(
                label="⬇️  Download Full CSV",
                data=f,
                file_name="giant_prawn_cracker_sales.csv",
                mime="text/csv",
                use_container_width=True,
            )
    else:
        st.caption("No data file yet.")
