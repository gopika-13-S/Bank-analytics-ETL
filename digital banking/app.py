from flask import Flask, request, jsonify
import sqlite3
import pandas as pd
import pyttsx3
import ollama
import threading
import json

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Data access
# ---------------------------------------------------------------------------

def get_data(risk_filter=None):
    conn = sqlite3.connect("data/banking_warehouse.db")
    if risk_filter and risk_filter != "ALL" and risk_filter != "FRAUD":
        df = pd.read_sql(
            "SELECT * FROM fact_transactions WHERE risk_flag = ?", conn, params=(risk_filter,)
        )
    elif risk_filter == "FRAUD":
        df = pd.read_sql("SELECT * FROM fact_transactions WHERE is_fraud = 1", conn)
    else:
        df = pd.read_sql("SELECT * FROM fact_transactions", conn)
    conn.close()
    return df


def speak_async(text):
    def run():
        engine = pyttsx3.init()
        engine.setProperty("rate", 150)
        engine.say(text)
        engine.runAndWait()
    threading.Thread(target=run).start()


# ---------------------------------------------------------------------------
# Row rendering — styled as a "recent activity" list instead of a raw table
# ---------------------------------------------------------------------------

RISK_STYLE = {
    "HIGH":   {"color": "var(--coral)",  "bg": "rgba(255,122,122,0.14)", "icon": "!"},
    "MEDIUM": {"color": "var(--amber)",  "bg": "rgba(255,200,118,0.14)", "icon": "~"},
    "LOW":    {"color": "var(--mint)",   "bg": "rgba(125,239,192,0.14)", "icon": "✓"},
}

# Self-contained SVG background — a faint "transaction network" of nodes and
# connecting lines. Encoded as a data URI so there's no external image to
# fetch, host, or break; tiles seamlessly behind both pages.
BG_PATTERN = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E"
    "%3Ccircle cx='20' cy='20' r='1.6' fill='%237DEFC0' fill-opacity='0.4'/%3E"
    "%3Ccircle cx='90' cy='55' r='1.2' fill='%237DEFC0' fill-opacity='0.25'/%3E"
    "%3Ccircle cx='140' cy='25' r='1.6' fill='%23B9A6FF' fill-opacity='0.3'/%3E"
    "%3Ccircle cx='55' cy='120' r='1.4' fill='%23B9A6FF' fill-opacity='0.28'/%3E"
    "%3Ccircle cx='125' cy='140' r='1.2' fill='%237DEFC0' fill-opacity='0.3'/%3E"
    "%3Cline x1='20' y1='20' x2='90' y2='55' stroke='%237DEFC0' stroke-opacity='0.16' stroke-width='0.6'/%3E"
    "%3Cline x1='90' y1='55' x2='140' y2='25' stroke='%23B9A6FF' stroke-opacity='0.14' stroke-width='0.6'/%3E"
    "%3Cline x1='55' y1='120' x2='90' y2='55' stroke='%237DEFC0' stroke-opacity='0.12' stroke-width='0.6'/%3E"
    "%3Cline x1='55' y1='120' x2='125' y2='140' stroke='%23B9A6FF' stroke-opacity='0.14' stroke-width='0.6'/%3E"
    "%3C/svg%3E"
)

def render_rows(df):
    rows_html = ""
    for _, r in df.head(20).iterrows():
        style = RISK_STYLE.get(r["risk_flag"], RISK_STYLE["LOW"])
        fraud_tag = '<span class="tag tag-fraud">FRAUD</span>' if r["is_fraud"] else ""
        fraud_class = " is-fraud" if r["is_fraud"] else ""
        risk_class = f"risk-{r['risk_flag'].lower()}"
        # every column on the row, so the detail modal can show fields beyond the 5 shown in the list
        detail_json = json.dumps(r.to_dict(), default=str).replace("'", "&#39;").replace('"', "&quot;")
        rows_html += f"""
        <div class="row {risk_class}{fraud_class}" onclick="openDetail(this)" data-detail='{detail_json}'>
            <div class="row-left">
                <div class="row-icon" style="background:{style['bg']}; color:{style['color']}">{style['icon']}</div>
                <div class="row-info">
                    <div class="row-title">{r['transaction_id']}<span class="tag" style="background:{style['bg']};color:{style['color']}">{r['risk_flag']}</span>{fraud_tag}</div>
                    <div class="row-sub">{r['type']}</div>
                </div>
            </div>
            <div class="row-amount">₹{float(r['amount']):,.2f}</div>
        </div>"""
    return rows_html or '<div class="empty">No transactions match this filter.</div>'


# ---------------------------------------------------------------------------
# Landing / front page
# ---------------------------------------------------------------------------

@app.route("/")
def landing():
    conn = sqlite3.connect("data/banking_warehouse.db")
    total = pd.read_sql("SELECT COUNT(*) c FROM fact_transactions", conn)["c"][0]
    fraud = pd.read_sql("SELECT COUNT(*) c FROM fact_transactions WHERE is_fraud = 1", conn)["c"][0]
    conn.close()

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pillar — Banking Fraud Intelligence</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
    * {{ box-sizing: border-box; }}
    html, body {{ height: 100%; }}
    body {{
        margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center;
        padding: 40px 20px; position: relative; overflow: hidden; cursor: pointer;
        background: #0B1210;
        color: #F2F5F3;
        font-family: 'Inter', sans-serif;
    }}
    body::before {{
        content: ''; position: fixed; inset: -10%; z-index: -2;
        background-image: url("{BG_PATTERN}"); background-repeat: repeat;
        animation: drift 24s linear infinite;
    }}
    body::after {{
        content: ''; position: fixed; inset: 0; z-index: -1; pointer-events: none;
        background:
            radial-gradient(circle at 20% 10%, rgba(125,239,192,0.12), transparent 40%),
            radial-gradient(circle at 85% 85%, rgba(185,166,255,0.10), transparent 40%);
        animation: glow-drift 10s ease-in-out infinite alternate;
    }}
    @keyframes drift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-160px, -160px); }} }}
    @keyframes glow-drift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-30px, 20px); }} }}
    .wrap {{ max-width: 480px; width: 100%; text-align: center; animation: rise-in 0.7s ease both; }}
    @keyframes rise-in {{ from {{ opacity: 0; transform: translateY(16px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    .brand {{ font-family: 'Space Grotesk', sans-serif; font-size: 15px; letter-spacing: 0.06em; color: #8A9691; text-transform: uppercase; margin-bottom: 36px; }}
    .brand b {{ color: #7DEFC0; }}

    .mock {{
        width: 100%; max-width: 300px; margin: 0 auto 36px; border-radius: 24px; padding: 22px;
        background: linear-gradient(145deg, #14312A, #0E1E1A);
        border: 1px solid rgba(255,255,255,0.06);
        box-shadow: 0 30px 70px -30px rgba(0,0,0,0.7);
        text-align: left; animation: float 4s ease-in-out infinite;
    }}
    @keyframes float {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-8px); }} }}
    .mock .row1 {{ display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #8A9691; margin-bottom: 18px; }}
    .mock .balance-label {{ font-size: 12px; color: #8A9691; }}
    .mock .balance {{ font-family: 'Space Grotesk', sans-serif; font-size: 28px; font-weight: 700; color: #7DEFC0; margin: 4px 0 18px; }}
    .mock .dots {{ display: flex; gap: 5px; }}
    .mock .dot {{ width: 5px; height: 5px; border-radius: 50%; background: #FF7A7A; }}
    .mock .dot:nth-child(2) {{ background: #FFC876; }}
    .mock .dot:nth-child(3) {{ background: #7DEFC0; }}

    h1 {{ font-family: 'Space Grotesk', sans-serif; font-size: 34px; font-weight: 600; line-height: 1.2; margin: 0 0 14px; }}
    h1 span {{ color: #7DEFC0; }}
    p.sub {{ color: #8A9691; font-size: 15px; line-height: 1.6; margin: 0 0 34px; }}

    .stats {{ display: flex; justify-content: center; gap: 28px; margin-bottom: 34px; }}
    .stat .num {{ font-family: 'Space Grotesk', sans-serif; font-size: 20px; font-weight: 700; color: #F2F5F3; }}
    .stat .lbl {{ font-size: 11px; color: #8A9691; text-transform: uppercase; letter-spacing: 0.03em; margin-top: 2px; }}

    .cta {{
        display: inline-flex; align-items: center; gap: 10px; background: #7DEFC0; color: #06120D;
        font-family: 'Inter', sans-serif; font-weight: 700; font-size: 15px; text-decoration: none;
        padding: 15px 30px; border-radius: 14px; transition: transform 0.15s ease, box-shadow 0.15s ease;
    }}
    .cta:hover {{ transform: translateY(-2px); box-shadow: 0 12px 30px -10px rgba(125,239,192,0.5); }}
    .hint {{ margin-top: 16px; font-size: 12px; color: #6E7873; }}

    #transition-overlay {{
        position: fixed; inset: 0; z-index: 200; background: #7DEFC0; pointer-events: none;
        clip-path: circle(0px at 50% 50%);
    }}
    #transition-overlay.active {{ animation: iris 0.6s cubic-bezier(.5,0,.2,1) forwards; }}
    @keyframes iris {{
        from {{ clip-path: circle(0px at var(--x, 50%) var(--y, 50%)); }}
        to   {{ clip-path: circle(150% at var(--x, 50%) var(--y, 50%)); }}
    }}
</style>
</head>
<body onclick="enterDashboard(event)">
    <div id="transition-overlay"></div>
    <div class="wrap">
        <div class="brand">Pillar <b>·</b> Fraud Intelligence</div>

        <div class="mock">
            <div class="row1"><span>Live monitoring</span><span>●●●</span></div>
            <div class="balance-label">Transactions tracked</div>
            <div class="balance">{total:,}</div>
            <div class="dots"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>
        </div>

        <h1>Catch Fraud <span>Before</span> It Spreads</h1>
        <p class="sub">Every transaction, scored and watched in real time — so risky activity gets flagged before it becomes a loss.</p>

        <div class="stats">
            <div class="stat"><div class="num">{total:,}</div><div class="lbl">Transactions</div></div>
            <div class="stat"><div class="num">{fraud:,}</div><div class="lbl">Flagged</div></div>
        </div>

        <a class="cta" href="/dashboard">Get Started →</a>
        <div class="hint">or tap anywhere to continue</div>
    </div>

<script>
    function enterDashboard(e) {{
        e.preventDefault();
        const overlay = document.getElementById('transition-overlay');
        overlay.style.setProperty('--x', e.clientX + 'px');
        overlay.style.setProperty('--y', e.clientY + 'px');
        overlay.classList.add('active');
        setTimeout(() => {{ window.location.href = '/dashboard'; }}, 550);
    }}
</script>
</body>
</html>"""
    return html


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@app.route("/dashboard")
def dashboard():
    risk_filter = request.args.get("risk", "ALL")
    df = get_data(risk_filter)
    all_df = get_data("ALL")

    total = len(all_df)
    fraud_count = int(all_df["is_fraud"].sum())
    high = int((all_df["risk_flag"] == "HIGH").sum())
    medium = int((all_df["risk_flag"] == "MEDIUM").sum())
    low = int((all_df["risk_flag"] == "LOW").sum())
    fraud_pct = round((fraud_count / total * 100), 1) if total else 0

    rows_html = render_rows(df)

    def active(tag):
        return "active" if risk_filter == tag else ""

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pillar — Fraud Monitoring</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
    :root {{
        --bg: #0B1210;
        --card: #121A18;
        --card-border: rgba(255,255,255,0.06);
        --mint: #7DEFC0;
        --mint-dim: rgba(125,239,192,0.16);
        --lavender: #B9A6FF;
        --coral: #FF7A7A;
        --amber: #FFC876;
        --blue: #7FB8FF;
        --text: #F2F5F3;
        --text-muted: #8A9691;
        --radius: 20px;
    }}
    * {{ box-sizing: border-box; }}
    body {{
        margin: 0; padding: 32px clamp(16px, 4vw, 48px) 60px; position: relative;
        background: var(--bg);
        color: var(--text);
        font-family: 'Inter', sans-serif;
        animation: page-in 0.5s ease both;
    }}
    @keyframes page-in {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    body::before {{
        content: ''; position: fixed; inset: -10%; z-index: -2;
        background-image: url("{BG_PATTERN}"); background-repeat: repeat;
        animation: drift 24s linear infinite;
    }}
    body::after {{
        content: ''; position: fixed; inset: 0; z-index: -1; pointer-events: none;
        background:
            radial-gradient(circle at 15% 0%, rgba(125,239,192,0.07), transparent 40%),
            radial-gradient(circle at 85% 10%, rgba(185,166,255,0.06), transparent 35%);
        animation: glow-drift 10s ease-in-out infinite alternate;
    }}
    @keyframes drift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-160px, -160px); }} }}
    @keyframes glow-drift {{ from {{ transform: translate(0, 0); }} to {{ transform: translate(-30px, 20px); }} }}
    .top {{ display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 28px; flex-wrap: wrap; gap: 12px; }}
    .brand {{ font-family: 'Space Grotesk', sans-serif; font-size: 15px; letter-spacing: 0.04em; color: var(--text-muted); text-transform: uppercase; }}
    .brand b {{ color: var(--mint); }}
    h1 {{ font-family: 'Space Grotesk', sans-serif; font-size: 30px; font-weight: 600; margin: 4px 0 0; }}
    .subtitle {{ color: var(--text-muted); font-size: 14px; margin-top: 4px; }}

    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; margin-bottom: 24px; }}
    .card {{
        background: var(--card); border: 1px solid var(--card-border); border-radius: var(--radius);
        padding: 18px 20px; cursor: pointer; transition: transform 0.15s ease, border-color 0.15s ease;
        position: relative; overflow: hidden;
    }}
    .card:hover {{ transform: translateY(-3px); border-color: rgba(125,239,192,0.35); }}
    .card.selected {{ border-color: var(--mint); box-shadow: 0 0 0 1px var(--mint), 0 8px 24px -8px rgba(125,239,192,0.35); }}
    .card .label {{ font-size: 12px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .card .value {{ font-family: 'Space Grotesk', sans-serif; font-size: 30px; font-weight: 600; margin-top: 6px; }}
    .v-cyan {{ color: var(--mint); }}
    .v-red {{ color: var(--coral); }}
    .v-orange {{ color: var(--amber); }}
    .v-yellow {{ color: #E8D77A; }}
    .v-green {{ color: var(--mint); }}

    .grid-2 {{ display: grid; grid-template-columns: 1.1fr 1.4fr; gap: 18px; margin-bottom: 24px; }}
    @media (max-width: 860px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}

    .panel {{ background: var(--card); border: 1px solid var(--card-border); border-radius: var(--radius); padding: 22px; }}
    .panel h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 15px; font-weight: 600; margin: 0 0 16px; color: var(--text); }}

    .donut-wrap {{ position: relative; display: flex; align-items: center; justify-content: center; }}
    .donut-center {{ position: absolute; text-align: center; pointer-events: none; }}
    .donut-center .num {{ font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 700; color: var(--mint); }}
    .donut-center .lbl {{ font-size: 11px; color: var(--text-muted); margin-top: 2px; }}

    .filters {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }}
    .pill {{
        padding: 9px 16px; border-radius: 999px; font-size: 13px; font-weight: 600; cursor: pointer;
        background: transparent; border: 1px solid var(--card-border); color: var(--text-muted);
        text-decoration: none; transition: 0.15s ease;
    }}
    .pill:hover {{ border-color: var(--mint); color: var(--text); }}
    .pill.active {{ background: var(--mint); border-color: var(--mint); color: #06120D; }}

    .actions {{ display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }}
    .btn {{ border: none; border-radius: 12px; padding: 12px 20px; font-size: 14px; font-weight: 600; cursor: pointer; font-family: inherit; }}
    .btn-ai {{ background: linear-gradient(135deg, var(--mint), var(--lavender)); color: #06120D; }}
    .btn-voice {{ background: transparent; border: 1px solid var(--card-border); color: var(--text); }}
    .btn:hover {{ opacity: 0.88; }}
    #loading {{ display: none; color: var(--lavender); font-size: 13px; }}

    .list-panel {{ background: var(--card); border: 1px solid var(--card-border); border-radius: var(--radius); padding: 10px 22px 8px; }}
    .list-panel h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 15px; padding-top: 12px; }}
    .row {{ display: flex; justify-content: space-between; align-items: center; padding: 14px 0; border-bottom: 1px solid var(--card-border); cursor: pointer; transition: background 0.12s ease; border-radius: 10px; }}
    .row:hover {{ background: rgba(255,255,255,0.03); padding-left: 8px; padding-right: 8px; }}
    .row:last-child {{ border-bottom: none; }}

    .overlay {{
        display: none; position: fixed; inset: 0; background: rgba(4,8,7,0.6);
        backdrop-filter: blur(3px); z-index: 50; align-items: center; justify-content: center; padding: 20px;
    }}
    .overlay.open {{ display: flex; }}
    .modal {{
        background: var(--card); border: 1px solid var(--card-border); border-radius: var(--radius);
        width: 100%; max-width: 420px; padding: 24px; box-shadow: 0 20px 60px -20px rgba(0,0,0,0.6);
        animation-duration: 0.25s; animation-timing-function: ease; animation-fill-mode: both;
    }}
    .modal.modal-anim {{ animation-name: modal-in; }}
    @keyframes modal-in {{ from {{ opacity: 0; transform: translateY(14px) scale(0.96); }} to {{ opacity: 1; transform: translateY(0) scale(1); }} }}

    .row.pulse {{ animation: row-pulse 0.55s ease; border-radius: 10px; }}
    @keyframes row-pulse {{ 0% {{ background: rgba(125,239,192,0.20); }} 100% {{ background: transparent; }} }}
    .row.risk-high.pulse, .row.is-fraud.pulse {{ animation-name: row-pulse-high; }}
    @keyframes row-pulse-high {{ 0% {{ background: rgba(255,122,122,0.24); }} 100% {{ background: transparent; }} }}
    .row.risk-medium.pulse {{ animation-name: row-pulse-medium; }}
    @keyframes row-pulse-medium {{ 0% {{ background: rgba(255,200,118,0.22); }} 100% {{ background: transparent; }} }}

    .btn-ai.loading {{ animation: ai-pulse 1s ease-in-out infinite; }}
    @keyframes ai-pulse {{
        0%, 100% {{ box-shadow: 0 0 0 0 rgba(125,239,192,0.45); }}
        50% {{ box-shadow: 0 0 0 10px rgba(125,239,192,0); }}
    }}
    .ai-box {{
        display: none; margin-top: 16px; padding: 16px 18px; border-radius: 14px;
        background: rgba(185,166,255,0.08); border: 1px solid rgba(185,166,255,0.25);
        opacity: 0; transform: translateY(10px); transition: opacity 0.35s ease, transform 0.35s ease;
    }}
    .ai-box.show {{ opacity: 1; transform: translateY(0); }}
    .ai-box p {{ margin: 0; line-height: 1.65; font-size: 14px; color: #DAD3F5; }}
    .modal-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }}
    .modal-head h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 17px; margin: 0; }}
    .modal-close {{ background: none; border: none; color: var(--text-muted); font-size: 20px; cursor: pointer; line-height: 1; }}
    .modal-close:hover {{ color: var(--text); }}
    .modal-field {{ display: flex; justify-content: space-between; padding: 11px 0; border-bottom: 1px solid var(--card-border); font-size: 14px; }}
    .modal-field:last-child {{ border-bottom: none; }}
    .modal-field .k {{ color: var(--text-muted); text-transform: capitalize; }}
    .modal-field .v {{ font-weight: 600; text-align: right; max-width: 60%; word-break: break-word; }}
    .row-left {{ display: flex; align-items: center; gap: 12px; }}
    .row-icon {{ width: 38px; height: 38px; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 14px; flex-shrink: 0; }}
    .row-title {{ font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 8px; }}
    .row-sub {{ font-size: 12px; color: var(--text-muted); margin-top: 2px; }}
    .row-amount {{ font-family: 'Space Grotesk', sans-serif; font-weight: 600; font-size: 15px; }}
    .tag {{ font-size: 10px; padding: 2px 8px; border-radius: 999px; font-weight: 700; letter-spacing: 0.03em; }}
    .tag-fraud {{ background: rgba(255,122,122,0.18); color: var(--coral); }}
    .empty {{ padding: 30px 0; text-align: center; color: var(--text-muted); font-size: 14px; }}
</style>
</head>
<body>

    <div class="top">
        <div>
            <div class="brand">Pillar <b>·</b> Fraud Monitoring</div>
            <h1>Transaction Overview</h1>
            <div class="subtitle">{total} transactions tracked · {fraud_pct}% flagged as fraud</div>
        </div>
    </div>

    <div class="cards">
        <a class="card {active('ALL')}" href="/dashboard?risk=ALL" style="text-decoration:none;color:inherit">
            <div class="label">Total</div><div class="value v-cyan">{total}</div>
        </a>
        <a class="card {active('FRAUD')}" href="/dashboard?risk=FRAUD" style="text-decoration:none;color:inherit">
            <div class="label">Fraud detected</div><div class="value v-red">{fraud_count}</div>
        </a>
        <a class="card {active('HIGH')}" href="/dashboard?risk=HIGH" style="text-decoration:none;color:inherit">
            <div class="label">High risk</div><div class="value v-orange">{high}</div>
        </a>
        <a class="card {active('MEDIUM')}" href="/dashboard?risk=MEDIUM" style="text-decoration:none;color:inherit">
            <div class="label">Medium risk</div><div class="value v-yellow">{medium}</div>
        </a>
        <a class="card {active('LOW')}" href="/dashboard?risk=LOW" style="text-decoration:none;color:inherit">
            <div class="label">Low risk</div><div class="value v-green">{low}</div>
        </a>
    </div>

    <div class="grid-2">
        <div class="panel">
            <h3>Risk breakdown</h3>
            <div class="donut-wrap">
                <canvas id="chart" width="230" height="230"></canvas>
                <div class="donut-center">
                    <div class="num">{fraud_count}</div>
                    <div class="lbl">flagged / {total}</div>
                </div>
            </div>
        </div>

        <div class="panel">
            <h3>Filter &amp; investigate</h3>
            <div class="filters">
                <a class="pill {active('ALL')}" href="/dashboard?risk=ALL">All</a>
                <a class="pill {active('HIGH')}" href="/dashboard?risk=HIGH">High risk</a>
                <a class="pill {active('MEDIUM')}" href="/dashboard?risk=MEDIUM">Medium risk</a>
                <a class="pill {active('LOW')}" href="/dashboard?risk=LOW">Low risk</a>
                <a class="pill {active('FRAUD')}" href="/dashboard?risk=FRAUD">Fraud only</a>
            </div>
            <div class="actions">
                <button class="btn btn-ai" onclick="getAIAnalysis()">✦ AI fraud analysis</button>
                <button class="btn btn-voice" onclick="speakReport()">🔊 Speak report</button>
                <span id="loading">Generating analysis…</span>
            </div>
            <div class="ai-box" id="ai-box"><p id="ai-text"></p></div>
        </div>
    </div>

    <div class="list-panel">
        <h3>Transactions — {risk_filter}</h3>
        {rows_html}
    </div>

    <div class="overlay" id="overlay" onclick="if(event.target===this) closeDetail()">
        <div class="modal">
            <div class="modal-head">
                <h3>Transaction detail</h3>
                <button class="modal-close" onclick="closeDetail()">✕</button>
            </div>
            <div id="modal-body"></div>
        </div>
    </div>

<script>
    new Chart(document.getElementById('chart'), {{
        type: 'doughnut',
        data: {{
            labels: ['High', 'Medium', 'Low'],
            datasets: [{{
                data: [{high}, {medium}, {low}],
                backgroundColor: ['#FF7A7A', '#FFC876', '#7DEFC0'],
                borderColor: '#121A18',
                borderWidth: 4,
                hoverOffset: 6
            }}]
        }},
        options: {{
            cutout: '72%',
            plugins: {{ legend: {{ position: 'bottom', labels: {{ color: '#8A9691', boxWidth: 10, padding: 16, font: {{ family: 'Inter', size: 12 }} }} }} }}
        }}
    }});

    function getAIAnalysis() {{
        const btn = document.querySelector('.btn-ai');
        const box = document.getElementById('ai-box');
        btn.classList.add('loading');
        document.getElementById('loading').style.display = 'inline';
        box.classList.remove('show');
        fetch('/ai-analysis')
            .then(r => r.json())
            .then(data => {{
                document.getElementById('ai-text').innerText = data.analysis;
                box.style.display = 'block';
                requestAnimationFrame(() => box.classList.add('show'));
                btn.classList.remove('loading');
                document.getElementById('loading').style.display = 'none';
            }})
            .catch(() => {{
                btn.classList.remove('loading');
                document.getElementById('loading').style.display = 'none';
                alert('AI analysis failed.');
            }});
    }}

    function speakReport() {{
        fetch('/speak')
            .then(r => r.json())
            .then(data => alert('🔊 ' + data.message));
    }}

    function openDetail(rowEl) {{
        rowEl.classList.add('pulse');
        setTimeout(() => rowEl.classList.remove('pulse'), 550);

        const data = JSON.parse(rowEl.getAttribute('data-detail'));
        const body = document.getElementById('modal-body');
        body.innerHTML = Object.entries(data).map(([k, v]) => {{
            const label = k.replace(/_/g, ' ');
            let value = v;
            if (k === 'is_fraud') value = (v == 1 || v === true) ? 'Yes' : 'No';
            return `<div class="modal-field"><span class="k">${{label}}</span><span class="v">${{value}}</span></div>`;
        }}).join('');

        const modal = document.querySelector('.modal');
        modal.classList.remove('modal-anim');
        void modal.offsetWidth; // restart the animation on repeat opens
        modal.classList.add('modal-anim');

        document.getElementById('overlay').classList.add('open');
    }}

    function closeDetail() {{
        document.getElementById('overlay').classList.remove('open');
    }}

    document.addEventListener('keydown', (e) => {{
        if (e.key === 'Escape') closeDetail();
    }});
</script>
</body>
</html>"""
    return html


# ---------------------------------------------------------------------------
# AI analysis + voice endpoints
# ---------------------------------------------------------------------------

@app.route("/ai-analysis")
def ai_analysis():
    conn = sqlite3.connect("data/banking_warehouse.db")
    fraud_df = pd.read_sql("SELECT * FROM fact_transactions WHERE is_fraud = 1 LIMIT 5", conn)
    conn.close()
    fraud_summary = fraud_df[["transaction_id", "amount", "type", "risk_flag"]].to_string(index=False)
    response = ollama.chat(
        model="llama3.2",
        messages=[{
            "role": "user",
            "content": (
                "You are a banking fraud analyst. Analyze these flagged transactions in "
                f"4-5 sentences. Be specific about amounts and patterns.\n\n{fraud_summary}"
            ),
        }],
    )
    return jsonify({"analysis": response["message"]["content"]})


@app.route("/speak")
def speak():
    conn = sqlite3.connect("data/banking_warehouse.db")
    df = pd.read_sql("SELECT * FROM fact_transactions", conn)
    conn.close()
    total = len(df)
    fraud = int(df["is_fraud"].sum())
    high = int((df["risk_flag"] == "HIGH").sum())
    text = (
        f"Banking Fraud Report. Total transactions: {total}. Fraud detected: {fraud}. "
        f"High risk transactions: {high}. Please review the flagged transactions immediately."
    )
    speak_async(text)
    return jsonify({"message": f"Speaking report — {fraud} frauds detected out of {total} transactions"})


if __name__ == "__main__":
    print("Dashboard running at http://127.0.0.1:5000")
    app.run(debug=True)
