"""Intelligent Inventory Management using Knapsack Optimization (Streamlit)."""
import time
from datetime import datetime
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from algorithms.greedy import fractional_knapsack
from algorithms.dynamic_programming import zero_one_knapsack
from utils.calculations import enrich, next_id, validate
from utils.export import result_to_csv, build_report

BASE = Path(__file__).parent
st.set_page_config(page_title="StockSense AI", page_icon="📦", layout="wide")
st.markdown(f"<style>{(BASE / 'assets/style.css').read_text()}</style>", unsafe_allow_html=True)
COLORS = ["#38bdf8", "#8b5cf6", "#22d3ee", "#6366f1", "#a78bfa", "#0ea5e9"]
CATS = ["Electronics", "Grocery", "Furniture", "Apparel", "Healthcare", "Other"]


def load_sample():
    return pd.read_csv(BASE / "data/sample_products.csv")


# ---------- session state ----------
ss = st.session_state
if "df" not in ss:
    ss.update(df=load_sample(), capacity=150.0, results={}, active=None, log=[])


def log(msg):
    ss.log.insert(0, f"{datetime.now():%H:%M:%S} · {msg}")


def run(key):
    """Run an algorithm on the real current inventory and store the result."""
    if ss.df.empty:
        st.toast("Inventory is empty - add products first.", icon="⚠️"); return
    fn = fractional_knapsack if key == "greedy" else zero_one_knapsack
    with st.spinner("Optimizing inventory..."):
        time.sleep(0.4)
        res = fn(ss.df.to_dict("records"), ss.capacity)
    ss.results[key], ss.active = res, key
    log(f"{res['algorithm']} → ₹{res['total_profit']:,.0f}, {res['utilization']:.0f}% used")
    st.toast(f"{res['algorithm']} complete", icon="✅")


def card(label, value, cls=""):
    return f'<div class="card {cls}"><div class="lbl">{label}</div><div class="val">{value}</div></div>'


def style(fig, h=340):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      height=h, margin=dict(l=10, r=10, t=40, b=10), colorway=COLORS)
    return fig


def show_result(res):
    full = res["utilization"] >= 50 and res["selected"]
    badge = '<span class="badge ok">✔ Optimization successful</span>' if full else \
            '<span class="badge warn">⚠ Low capacity utilization</span>'
    st.markdown(f"**{res['algorithm']}** &nbsp; {badge}", unsafe_allow_html=True)
    c = st.columns(4)
    for col, (l, v) in zip(c, [("Total weight", f"{res['total_weight']:.2f} kg"),
                               ("Total profit", f"₹{res['total_profit']:,.0f}"),
                               ("Remaining", f"{res['remaining']:.2f} kg"),
                               ("Items", len(res["selected"]))]):
        col.markdown(card(l, v, "good" if full else "warn"), unsafe_allow_html=True)
    st.progress(min(res["utilization"] / 100, 1.0), text=f"Capacity utilization {res['utilization']:.1f}%")
    t = pd.DataFrame(res["selected"])
    if not t.empty:
        t["Fraction"] = (t["Fraction"] * 100).round(1).astype(str) + "%"
        st.dataframe(t, use_container_width=True, hide_index=True)
    d1, d2, _ = st.columns([1, 1, 3])
    d1.download_button("⬇ CSV", result_to_csv(res), "optimization_results.csv", "text/csv", key="csv" + res["algorithm"])
    d2.download_button("📄 Report", build_report(res, ss.df), "inventory_report.txt", key="rep" + res["algorithm"])


# ---------- sidebar ----------
with st.sidebar:
    st.markdown('<div class="brand">📦 StockSense AI</div>', unsafe_allow_html=True)
    page = st.radio("nav", ["📊  Dashboard", "🗂️  Products", "⚙️  Optimizer", "⚖️  Comparison", "🏭  Capacity & Data"],
                    label_visibility="collapsed")
    st.divider()
    ss.capacity = st.number_input("Storage capacity (kg)", 1.0, 100000.0, float(ss.capacity), 5.0)
    st.caption("Changing capacity updates every page. Re-run optimizers to refresh results.")

active = ss.results.get(ss.active)
df = enrich(ss.df, active)

# ---------- pages ----------
if page.endswith("Dashboard"):
    st.title("Warehouse Dashboard")
    tw = ss.df["Weight"].sum()
    sel_w = active["total_weight"] if active else 0
    util = sel_w / ss.capacity * 100
    k = st.columns(6)
    for col, (l, v) in zip(k, [("Total products", len(ss.df)), ("Inventory weight", f"{tw:,.1f} kg"),
                               ("Potential profit", f"₹{ss.df['Profit'].sum():,.0f}"),
                               ("Storage capacity", f"{ss.capacity:,.0f} kg"),
                               ("Selected", len(active["selected"]) if active else 0),
                               ("Utilization", f"{util:.1f}%")]):
        col.markdown(card(l, v), unsafe_allow_html=True)
    a, b = st.columns(2)
    a.plotly_chart(style(px.pie(ss.df, names="Category", values="Weight", hole=.55, title="Inventory distribution (weight)")), use_container_width=True)
    b.plotly_chart(style(px.bar(df.sort_values("Profit", ascending=False), x="Name", y="Profit", color="Status", title="Profit comparison")), use_container_width=True)
    c, d = st.columns([3, 2])
    c.plotly_chart(style(px.scatter(df, x="Weight", y="Profit", size="Profit/kg", color="Category", hover_name="Name", title="Weight vs Profit")), use_container_width=True)
    with d:
        st.markdown("##### Recent optimization activity")
        st.markdown("".join(f'<div class="act">{m}</div>' for m in ss.log[:6]) or '<div class="act">No runs yet.</div>', unsafe_allow_html=True)
        st.markdown("##### Quick actions")
        q = st.columns(2)
        if q[0].button("Run Greedy", use_container_width=True): run("greedy"); st.rerun()
        if q[1].button("Run DP", use_container_width=True): run("dp"); st.rerun()

elif page.endswith("Products"):
    st.title("Product Management")
    f1, f2 = st.columns([2, 1])
    q = f1.text_input("🔍 Search by name")
    cat = f2.selectbox("Category", ["All"] + sorted(ss.df["Category"].unique()))
    view = df[df["Name"].str.contains(q, case=False, na=False)] if q else df
    view = view if cat == "All" else view[view["Category"] == cat]
    st.dataframe(view.rename(columns={"Weight": "Weight (kg)", "Profit": "Profit (₹)"}), use_container_width=True, hide_index=True,
                 column_config={"Profit (₹)": st.column_config.NumberColumn(format="₹%d")})
    t1, t2, t3 = st.tabs(["➕ Add", "✏️ Edit", "🗑️ Delete"])
    with t1:
        with st.form("add", clear_on_submit=True):
            c = st.columns(4)
            n, ct = c[0].text_input("Name"), c[1].selectbox("Category", CATS)
            w, p = c[2].number_input("Weight (kg)", 0.0, step=0.5), c[3].number_input("Profit (₹)", 0.0, step=100.0)
            if st.form_submit_button("Add product"):
                err = validate(n, w, p, ss.df)
                if err: st.toast(err, icon="❌")
                else:
                    ss.df.loc[len(ss.df)] = [next_id(ss.df), n.strip(), ct, w, p]
                    log(f"Added {n.strip()}"); st.toast("Product added", icon="✅"); st.rerun()
    with t2:
        if ss.df.empty: st.info("No products.")
        else:
            pid = st.selectbox("Product", ss.df["ID"], format_func=lambda i: f"{i} - {ss.df.set_index('ID').loc[i, 'Name']}")
            r = ss.df[ss.df["ID"] == pid].iloc[0]
            c = st.columns(4)
            n = c[0].text_input("Name ", r["Name"])
            ct = c[1].selectbox("Category ", CATS, index=CATS.index(r["Category"]) if r["Category"] in CATS else 5)
            w, p = c[2].number_input("Weight (kg) ", 0.0, value=float(r["Weight"]), step=0.5), c[3].number_input("Profit (₹) ", 0.0, value=float(r["Profit"]), step=100.0)
            if st.button("Save changes"):
                err = validate(n, w, p, ss.df, ignore_id=pid)
                if err: st.toast(err, icon="❌")
                else:
                    ss.df.loc[ss.df["ID"] == pid, ["Name", "Category", "Weight", "Profit"]] = [n.strip(), ct, w, p]
                    log(f"Edited {pid}"); st.toast("Updated", icon="✅"); st.rerun()
    with t3:
        if not ss.df.empty:
            pid = st.selectbox("Product to delete", ss.df["ID"], key="del")
            if st.button("Delete product"):
                ss.df = ss.df[ss.df["ID"] != pid].reset_index(drop=True); log(f"Deleted {pid}")
                ss.results, ss.active = {}, None; st.toast("Deleted", icon="🗑️"); st.rerun()

elif page.endswith("Optimizer"):
    st.title("Knapsack Optimizer")
    st.caption(f"Capacity: {ss.capacity:.1f} kg · {len(ss.df)} products")
    c = st.columns(2)
    if c[0].button("▶ Run Greedy (Fractional)", use_container_width=True): run("greedy")
    if c[1].button("▶ Run Dynamic Programming (0/1)", use_container_width=True): run("dp")
    if ss.active: show_result(ss.results[ss.active])
    else: st.info("Run an algorithm to see results.")

elif page.endswith("Comparison"):
    st.title("Algorithm Comparison")
    if st.button("Run both algorithms"): run("greedy"); run("dp")
    g, d = ss.results.get("greedy"), ss.results.get("dp")
    if g and d:
        diff = g["total_profit"] - d["total_profit"]
        k = st.columns(4)
        for col, (l, v) in zip(k, [("Greedy profit", f"₹{g['total_profit']:,.0f}"), ("DP profit", f"₹{d['total_profit']:,.0f}"),
                                   ("Profit difference", f"₹{abs(diff):,.0f}"), ("Better (valid) for whole items", "DP" if diff > 0 else "Tie" if diff == 0 else "DP")]):
            col.markdown(card(l, v), unsafe_allow_html=True)
        rows = [("Total profit (₹)", "total_profit"), ("Total weight (kg)", "total_weight"), ("Execution time (ms)", "time_ms"), ("Utilization (%)", "utilization")]
        cc = st.columns(4)
        for col, (t, key) in zip(cc, rows):
            fig = go.Figure(go.Bar(x=["Greedy", "DP"], y=[g[key], d[key]], marker_color=["#38bdf8", "#8b5cf6"], text=[f"{g[key]:.2f}", f"{d[key]:.2f}"]))
            col.plotly_chart(style(fig.update_layout(title=t), 300), use_container_width=True)
        st.dataframe(pd.DataFrame({"Metric": ["Selected products", "Whole / partial items"],
                                   "Greedy": [len(g["selected"]), f"{sum(s['Fraction'] >= .999 for s in g['selected'])} / {sum(s['Fraction'] < .999 for s in g['selected'])}"],
                                   "DP": [len(d["selected"]), f"{len(d['selected'])} / 0"]}), hide_index=True, use_container_width=True)
        st.markdown("""#### Why can the results differ?
- **Greedy (fractional)** picks by best profit-per-kg and may *split* the last item. Splitting is allowed, so it is optimal for the fractional problem and its profit is an **upper bound**.
- **DP (0/1)** must take each item whole or not at all. Greedy's choice can leave unused space that a whole item can't fill, so DP examines all combinations through its table to find the best whole-item set.
- Greedy is O(n log n) and very fast; DP is O(n × W) and slower, but exact for 0/1. Greedy ≥ DP profit whenever the last item is split.""")
    else: st.info("Click **Run both algorithms** to compare.")

else:
    st.title("Capacity & Data")
    st.markdown(card("Remaining storage", f"{(ss.capacity - (active['total_weight'] if active else 0)):,.1f} kg"), unsafe_allow_html=True)
    st.progress(min((active["utilization"] if active else 0) / 100, 1.0), text="Current utilization")
    c = st.columns(3)
    if c[0].button("Re-run last algorithm") and ss.active: run(ss.active); st.rerun()
    if c[1].button("Load sample inventory"):
        ss.df, ss.results, ss.active = load_sample(), {}, None; log("Sample inventory loaded"); st.toast("Sample loaded", icon="📦"); st.rerun()
    if c[2].button("Reset inventory"):
        ss.df, ss.results, ss.active, ss.log = ss.df.iloc[0:0], {}, None, []; st.toast("Inventory cleared", icon="🧹"); st.rerun()
    st.download_button("⬇ Export full inventory (CSV)", ss.df.to_csv(index=False).encode(), "inventory.csv", "text/csv")
