import os
import json
import pandas as pd
import requests
import streamlit as st
import matplotlib.pyplot as plt

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")
HISTORY_PATH = "eval/history.jsonl"

st.set_page_config(page_title="Enterprise Copilot Dashboard", layout="wide")

st.title("📊 Enterprise Copilot — Metrics Dashboard")

# -------- Helpers --------
def load_history(path: str):
    if not os.path.exists(path):
        return pd.DataFrame()
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    # make timestamp sortable
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df = df.sort_values("timestamp")
    return df

def get_json(url: str):
    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

# -------- Live backend status --------
colA, colB, colC = st.columns(3)

with colA:
    health = get_json(f"{API_BASE}/health")
    if isinstance(health, dict) and health.get("status") == "ok":
        st.success("Backend: Healthy ✅")
    else:
        st.error(f"Backend: Not reachable ❌")

with colB:
    idx = get_json(f"{API_BASE}/metrics/index")
    if isinstance(idx, dict) and "meta_rows" in idx:
        st.info(f"Indexed chunks (meta rows): {idx['meta_rows']}")
        st.caption(f"Index dir: {idx.get('index_dir')}")
    else:
        st.warning("Index stats unavailable")

with colC:
    latest = get_json(f"{API_BASE}/metrics/eval/latest")
    if latest.get("ok"):
        st.success("Eval history: Found ✅")
        st.caption(f"Latest run: {latest['latest'].get('timestamp')}")
    else:
        st.warning("Eval history: Not found yet")

st.divider()

# -------- History charts --------
df = load_history(HISTORY_PATH)

if df.empty:
    st.warning("No eval runs found yet. Run: python eval/run_eval.py")
    st.stop()

# KPI row
latest_row = df.iloc[-1].to_dict()
k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("Pass rate (%)", f"{latest_row.get('pass_rate', 0)}")
k2.metric("Avg latency (s)", f"{latest_row.get('avg_latency_s', 0)}")
k3.metric("P95 latency (s)", f"{latest_row.get('p95_latency_s', None)}")
k4.metric("Avg citations", f"{latest_row.get('avg_citations', 0)}")
k5.metric("Total cases", f"{latest_row.get('total', 0)}")

st.divider()

# Charts: do not set colors (per tool rules in general; here Streamlit+matplotlib is fine)
c1, c2 = st.columns(2)

with c1:
    st.subheader("Pass rate over time")
    fig = plt.figure()
    plt.plot(df["timestamp"], df["pass_rate"])
    plt.xticks(rotation=25)
    plt.ylabel("Pass rate (%)")
    plt.xlabel("Run time")
    st.pyplot(fig)

with c2:
    st.subheader("Latency over time")
    fig = plt.figure()
    plt.plot(df["timestamp"], df["avg_latency_s"], label="Avg latency")
    if "p95_latency_s" in df.columns:
        plt.plot(df["timestamp"], df["p95_latency_s"], label="P95 latency")
    plt.xticks(rotation=25)
    plt.ylabel("Seconds")
    plt.xlabel("Run time")
    plt.legend()
    st.pyplot(fig)

c3, c4 = st.columns(2)

with c3:
    st.subheader("Refusal rate over time")
    if "refusal_rate" in df.columns:
        fig = plt.figure()
        plt.plot(df["timestamp"], df["refusal_rate"])
        plt.xticks(rotation=25)
        plt.ylabel("Refusal rate (%)")
        plt.xlabel("Run time")
        st.pyplot(fig)
    else:
        st.info("refusal_rate not found in history. Ensure run_eval writes it.")

with c4:
    st.subheader("Avg citations over time")
    fig = plt.figure()
    plt.plot(df["timestamp"], df["avg_citations"])
    plt.xticks(rotation=25)
    plt.ylabel("Avg citations")
    plt.xlabel("Run time")
    st.pyplot(fig)

st.divider()

st.subheader("📄 Recent runs (history.jsonl)")
st.dataframe(df.tail(20), use_container_width=True)
