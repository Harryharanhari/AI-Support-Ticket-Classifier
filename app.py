"""
app.py — AI Support Ticket Classifier | Streamlit Frontend
Run: streamlit run app.py
"""

import json
import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv

from utils.constants import (
    APP_TITLE, APP_SUBTITLE, GROQ_MODELS, DEFAULT_MODEL_LABEL,
    PRIORITY_COLORS, PRIORITIES, SENTIMENTS,
)
from utils.helpers import (
    get_priority_color, get_sentiment_display, get_team_label,
    get_category_label, confidence_tier, format_ticket_text, format_email_text, now_iso,
)
from services.llm_service import init_groq_client
from services.classifier import classify_ticket
from sample_data import SAMPLE_TICKETS

load_dotenv()

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title=APP_TITLE, page_icon="🎯", layout="wide", initial_sidebar_state="expanded")

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

*, html, body {{ font-family: 'Outfit', sans-serif !important; box-sizing: border-box; }}
code, pre {{ font-family: 'JetBrains Mono', monospace !important; }}

.stApp {{
    background: radial-gradient(circle at 50% 0%, #1c2333 0%, #0d1117 100%) !important;
}}

section.main > div, .block-container {{
    background: transparent !important;
    padding-top: 2rem !important;
    max-width: 1400px !important;
}}

/* Glassmorphism Cards */
.glass-card {{
    background: rgba(22, 27, 39, 0.75) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 24px !important;
    padding: 1.8rem !important;
    margin-bottom: 2rem !important;
    box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.4) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}}
.glass-card:hover {{
    border-color: rgba(124, 58, 237, 0.5) !important;
    transform: translateY(-4px) !important;
    box-shadow: 0 20px 50px 0 rgba(0, 0, 0, 0.5) !important;
}}

/* Sidebar Styling */
[data-testid="stSidebar"] {{
    background: #0d1117 !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
}}

/* Generic fix for any widget with icons to prevent text/icon overlap */
[data-testid="stIcon"], .st-emotion-cache-1v0z4nx, .st-emotion-cache-6q9sum {{
    font-family: 'Material Icons' !important;
    speak: none;
    text-transform: none;
    line-height: 1;
    -webkit-font-smoothing: antialiased;
    margin-right: 0.8rem !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
}}

/* Ensure the 'check' and 'expand_more' text ligatures are not visible if font fails */
[data-testid="stStatusWidget"] [data-testid="stStatusWidget-icon"],
.stPopover button [data-testid="stIcon"] {{
    color: transparent !important;
    text-indent: -9999px !important;
    overflow: hidden !important;
    width: 24px !important;
    height: 24px !important;
    background-repeat: no-repeat !important;
    background-position: center !important;
}}

/* Custom Header */
.premium-header {{
    background: linear-gradient(135deg, rgba(124, 58, 237, 0.15) 0%, rgba(37, 99, 235, 0.15) 100%);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 28px;
    padding: 3rem;
    margin-bottom: 3rem;
    display: flex;
    align-items: center;
    gap: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow: inset 0 0 20px rgba(0,0,0,0.2);
}}
.premium-header::after {{
    content: '';
    position: absolute;
    top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle, rgba(124, 58, 237, 0.1) 0%, transparent 70%);
    pointer-events: none;
}}
.header-text h1 {{
    font-size: 3.2rem !important;
    font-weight: 900 !important;
    margin: 0 !important;
    background: linear-gradient(to right, #fff 30%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.04em;
    line-height: 1.1 !important;
}}
.header-text p {{
    color: #94a3b8 !important;
    font-size: 1.25rem !important;
    margin-top: 0.8rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.02em;
}}

/* Buttons */
.stButton > button {{
    background: linear-gradient(135deg, #7C3AED 0%, #4F46E5 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.85rem 2rem !important;
    font-weight: 700 !important;
    font-size: 1.1rem !important;
    box-shadow: 0 6px 20px rgba(124, 58, 237, 0.4) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    width: 100% !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}}
.stButton > button:hover {{
    transform: translateY(-2px) !important;
    box-shadow: 0 12px 30px rgba(124, 58, 237, 0.6) !important;
    filter: brightness(1.2) !important;
}}

/* Inputs */
input, textarea, .stTextInput input, .stTextArea textarea {{
    background: rgba(15, 23, 42, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 14px !important;
    color: #f8fafc !important;
    padding: 16px !important;
    font-size: 1rem !important;
}}
input:focus, textarea:focus {{
    border-color: #7C3AED !important;
    box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.3) !important;
    background: rgba(15, 23, 42, 0.8) !important;
}}

/* Typography */
h1, h2, h3 {{
    margin-bottom: 1.5rem !important;
    margin-top: 1rem !important;
}}
.stMarkdown h3 {{
    border-bottom: 2px solid rgba(124, 58, 237, 0.2);
    padding-bottom: 0.5rem;
    display: inline-block;
    margin-bottom: 2rem !important;
}}

/* Custom components */
.badge {{
    background: rgba(124, 58, 237, 0.2);
    color: #c4b5fd;
    padding: 6px 14px;
    border-radius: 100px;
    font-size: 0.8rem;
    font-weight: 700;
    border: 1px solid rgba(124, 58, 237, 0.4);
    letter-spacing: 0.05em;
}}
.priority-chip {{
    padding: 8px 18px;
    border-radius: 14px;
    font-weight: 900;
    text-transform: uppercase;
    font-size: 0.85rem;
    letter-spacing: 0.1em;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}}
.conf-bar-bg {{
    height: 14px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 100px;
    width: 100%;
    position: relative;
}}
.conf-bar-fill {{
    height: 100%;
    border-radius: 100px;
    transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
}}
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
for key, default in [("history", []), ("client", None), ("last_result", None), ("auto_classify", False)]:
    if key not in st.session_state:
        st.session_state[key] = default

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=120)
    else:
        st.markdown("### 🎯 Ticket AI")
    
    st.markdown("### ⚡ AI Settings")
    
    api_key = st.text_input(
        "Groq API Key", type="password",
        value=os.getenv("GROQ_API_KEY", ""),
        placeholder="gsk_...",
    )
    if api_key:
        try:
            if st.session_state.client is None:
                st.session_state.client = init_groq_client(api_key)
            st.success("✨ Groq Connected")
        except Exception as e:
            st.error(f"❌ {e}")
            st.session_state.client = None

    model_label = st.selectbox("Intelligence Level", list(GROQ_MODELS.keys()), index=0)
    selected_model = GROQ_MODELS[model_label]
    
    st.session_state.auto_classify = st.toggle("🚀 Real-time Mode", value=st.session_state.auto_classify, help="Classify automatically when typing finishes")

    st.divider()
    st.markdown("### 📈 Live Stats")
    h = st.session_state.history
    total = len(h)
    if total > 0:
        critical = sum(1 for r in h if r.get("priority") == "Critical")
        avg_conf = sum(r.get("confidence_score", 0) for r in h) / total
        
        # Custom HTML metrics to prevent sidebar overlapping
        st.html(f"""
        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:10px; margin-bottom:1rem;">
            <div style="background:rgba(255,255,255,0.03); padding:12px; border-radius:12px; border:1px solid rgba(255,255,255,0.05); text-align:center;">
                <div style="color:#64748b; font-size:0.7rem; font-weight:700; text-transform:uppercase;">Tickets</div>
                <div style="color:#fff; font-size:1.4rem; font-weight:800;">{total}</div>
            </div>
            <div style="background:rgba(239,68,68,0.05); padding:12px; border-radius:12px; border:1px solid rgba(239,68,68,0.1); text-align:center;">
                <div style="color:#ef4444; font-size:0.7rem; font-weight:700; text-transform:uppercase;">Critical</div>
                <div style="color:#fff; font-size:1.4rem; font-weight:800;">{critical}</div>
            </div>
        </div>
        """)
        st.progress(avg_conf, text=f"Avg. Confidence: {avg_conf:.0%}")
    else:
        st.info("No tickets analyzed yet.")

# ── Header ────────────────────────────────────────────────────────────────────
st.html(f"""
<div class="premium-header">
    <div class="header-text">
        <h1>{APP_TITLE}</h1>
        <p>{APP_SUBTITLE} • Advanced LLaMA 3.3 Engine</p>
    </div>
</div>
""")

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🎯 Classification", "📊 Intelligence Dashboard", "📚 Documentation"])

# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 — Classification
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    col1, col2 = st.columns([1.1, 1], gap="large")

    with col1:
        st.markdown("### 📥 Input Channel")
        
        # Load Demo
        demo_choice = st.selectbox(
            "💡 Load Intelligence Template",
            ["— Choose a sample —"] + list(SAMPLE_TICKETS.keys()),
            key="demo_sel_v2",
        )
        demo = SAMPLE_TICKETS.get(demo_choice, {})

        input_mode = st.radio(
            "Channel Type", ["Form", "Email"],
            horizontal=True, key="chan_radio"
        )

        ticket_text = ""

        if input_mode == "Form":
            f_name = st.text_input("Customer Name", value=demo.get("name", ""), placeholder="e.g. John Doe")
            f_email = st.text_input("Customer Email", value=demo.get("email", ""), placeholder="e.g. john@example.com")
            f_subj = st.text_input("Issue Subject", value=demo.get("subject", ""), placeholder="Brief summary...")
            f_body = st.text_area("Full Message Content", value=demo.get("body", ""), height=220, placeholder="Describe the issue in detail...")
            if f_body.strip():
                ticket_text = format_ticket_text("Web Form", f_name, f_email, f_subj, f_body)
        else:
            default_email = demo.get("raw_email", "") if demo.get("input_type") == "email" else ""
            raw_email = st.text_area(
                "Paste Intelligence Payload (Raw Email)",
                value=default_email,
                height=350,
                placeholder="Headers, subject, and body...",
            )
            if raw_email.strip():
                ticket_text = format_email_text(raw_email)

        st.markdown("")
        # The button is still there for manual trigger
        classify_btn = st.button("🚀 Analyze Intelligence", key="manual_btn")

    with col2:
        st.markdown("### 🧠 AI Classification Result")
        
        # Real-time trigger check
        trigger_classify = classify_btn
        if st.session_state.auto_classify and ticket_text:
            # We use a hash of the text to see if it changed
            current_hash = hash(ticket_text + selected_model)
            if st.session_state.get("last_hash") != current_hash:
                trigger_classify = True
                st.session_state.last_hash = current_hash

        if trigger_classify and ticket_text:
            if not st.session_state.client:
                st.error("Please provide a Groq API key in the sidebar.")
            else:
                with st.status("🧠 Processing Intelligence...", expanded=True) as status:
                    st.write("🔍 Scanning for PII and Legal Threats...")
                    result = classify_ticket(st.session_state.client, selected_model, ticket_text)
                    st.write("🔗 Extracting structured insights...")
                    st.write("✅ Validation complete.")
                    status.update(label=f"Analysis Finished ({result.get('latency_ms', 0)}ms)", state="complete", expanded=False)
                    
                    st.session_state.history.append(result)
                    st.session_state.last_result = result

        res = st.session_state.last_result
        if res:
            p = res.get("priority", "Medium")
            p_color = get_priority_color(p)
            score = res.get("confidence_score", 0.0)
            t_label, t_color = confidence_tier(score)
            s_label, s_color = get_sentiment_display(res.get("sentiment", "Neutral"))

            # Glass Card Result — Using st.html for guaranteed rendering
            st.html(f"""
<style>
    .result-card {{
        background: rgba(22, 27, 39, 0.75);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 24px;
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.4);
        font-family: 'Outfit', sans-serif;
        color: #fff;
    }}
    .p-chip {{
        padding: 8px 18px;
        border-radius: 14px;
        font-weight: 900;
        text-transform: uppercase;
        font-size: 0.85rem;
        letter-spacing: 0.1em;
        background: {p_color}4d;
        color: {p_color};
        border: 1px solid {p_color}60;
    }}
    .b-badge {{
        background: rgba(124, 58, 237, 0.2);
        color: #c4b5fd;
        padding: 6px 14px;
        border-radius: 100px;
        font-size: 0.8rem;
        font-weight: 700;
        border: 1px solid rgba(124, 58, 237, 0.4);
    }}
    .conf-bar-outer {{
        height: 14px;
        background: rgba(255, 255, 255, 0.05);
        border-radius: 100px;
        width: 100%;
        margin: 1.2rem 0;
        position: relative;
        overflow: hidden;
    }}
    .conf-bar-inner {{
        height: 100%;
        border-radius: 100px;
        background: linear-gradient(90deg, {t_color}80, {t_color});
        width: {score*100}%;
    }}
</style>
<div class="result-card">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1.8rem;">
        <span class="p-chip">{p}</span>
        <span class="b-badge">LATENCY: {res.get('latency_ms', 0)}ms</span>
    </div>
    
    <h3 style="margin:0 0 1.2rem 0; color:#fff; font-size:1.4rem; font-weight:800; border:none; padding:0;">{res.get('summary', '')}</h3>
    
    <div style="background:rgba(255,255,255,0.03); border-radius:14px; padding:1.4rem; margin-bottom:1.8rem; border-left:5px solid #7C3AED;">
        <small style="color:#94a3b8; text-transform:uppercase; font-size:0.75rem; font-weight:800; letter-spacing:0.08em;">Recommended Action</small>
        <p style="margin:0.6rem 0 0 0; font-size:1.05rem; color:#f1f5f9; line-height:1.6; font-weight:500;">{res.get('recommended_action', '')}</p>
    </div>

    <div style="display:grid; grid-template-columns: 1fr 1fr; gap:1.2rem;">
        <div style="background:rgba(0,0,0,0.3); padding:1.2rem; border-radius:16px; border:1px solid rgba(255,255,255,0.05);">
            <small style="color:#64748b; font-size:0.7rem; font-weight:800; text-transform:uppercase;">Assigned Team</small>
            <div style="color:#fff; font-weight:700; margin-top:8px; font-size:1rem;">{get_team_label(res.get('assigned_team',''))}</div>
        </div>
        <div style="background:rgba(0,0,0,0.3); padding:1.2rem; border-radius:16px; border:1px solid rgba(255,255,255,0.05);">
            <small style="color:#64748b; font-size:0.7rem; font-weight:800; text-transform:uppercase;">User Sentiment</small>
            <div style="color:{s_color}; font-weight:700; margin-top:8px; font-size:1rem;">{s_label}</div>
        </div>
    </div>

    <div style="margin-top:2.2rem;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.8rem;">
            <small style="color:#64748b; font-size:0.7rem; font-weight:800; text-transform:uppercase;">Confidence Score</small>
            <span style="color:{t_color}; font-size:0.9rem; font-weight:900;">{t_label} ({score:.1%})</span>
        </div>
        <div class="conf-bar-outer">
            <div class="conf-bar-inner"></div>
        </div>
    </div>
    
    <div style="margin-top:1.5rem; text-align:right;">
        <code style="background:transparent; color:#475569; font-size:0.75rem; font-weight:600;">INTEL_ID: {res.get('ticket_id','')}</code>
    </div>
</div>""")

            # Interactive Controls
            c1, c2 = st.columns(2)
            with c1:
                st.download_button("📂 Export JSON", json.dumps(res, indent=2), f"{res.get('ticket_id')}.json", "application/json", use_container_width=True)
            with c2:
                # Better way to show summary for copying
                with st.popover("📋 View Summary", use_container_width=True):
                    st.write("Click below to copy:")
                    st.code(res.get("summary"), language="text")

        else:
            st.html("""<div style="text-align:center; padding:5rem 2rem; background:rgba(255,255,255,0.02); border: 2px dashed rgba(255,255,255,0.1); border-radius:30px;">
    <div style="font-size:4.5rem; margin-bottom:1.5rem; filter: drop-shadow(0 0 20px rgba(124,58,237,0.3));">🌌</div>
    <h2 style="color:#fff; margin-bottom:0.75rem; font-weight:800;">Neural Engine Standby</h2>
    <p style="color:#64748b; max-width:400px; margin:0 auto; font-size:1.1rem; line-height:1.6;">Upload a ticket or select a template on the left to begin real-time neural classification.</p>
</div>""")

# ── Analytics & Docs ──────────────────────────────────────────────────────────
with tab2:
    if not h:
        st.warning("Intelligence dashboard is empty. Process some tickets to see live data.")
    else:
        df = pd.DataFrame(h)
        st.markdown("### 📈 Live Intelligence Dashboard")
        
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Throughput", len(df), "+1" if len(df) > 1 else None)
        m2.metric("Avg Speed", f"{df.latency_ms.mean():.0f}ms")
        m3.metric("Avg Accuracy", f"{df.confidence_score.mean():.0%}")
        m4.metric("Risk Level", "Critical" if (df.priority=="Critical").any() else "Low")

        st.markdown("---")
        c1, c2 = st.columns(2)
        
        with c1:
            cat_df = df["issue_category"].value_counts().reset_index()
            fig = px.bar(cat_df, x="count", y="issue_category", orientation="h",
                         title="Volume by Category", color="count", 
                         color_continuous_scale="Purples", template="plotly_dark")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            pri_df = df["priority"].value_counts().reset_index()
            fig = px.pie(pri_df, values="count", names="priority", hole=0.6,
                         title="Priority Split", template="plotly_dark",
                         color_discrete_map={"Critical":"#ef4444", "High":"#f59e0b", "Medium":"#eab308", "Low":"#10b981"})
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("### 🗂️ Intelligence Archive")
        st.dataframe(df[["ticket_id", "issue_category", "priority", "sentiment", "latency_ms"]], use_container_width=True)

with tab3:
    st.markdown("""
    ### 📖 Engine Documentation
    
    The **AI Support Ticket Classifier** uses an advanced orchestrator to process incoming support intelligence payloads.
    
    #### 🚀 The Pipeline
    1. **Pre-Processing**: Scans for PII (emails, phones, cards) and legal threats using regex and keyword heuristic.
    2. **Neural Inference**: Dispatches the payload to Groq's LLaMA 3.3-70B model with a specialized enterprise system prompt.
    3. **Schema Validation**: Forces the LLM output through a strict Pydantic model (`TicketClassification`) to ensure 100% JSON reliability.
    4. **Post-Enrichment**: Injects latency metrics, ticket IDs, and overrides priority if legal threats were found.
    
    #### ⚖️ Governance & Rules
    - **Critical Priority**: Forced for legal threats, payment fraud, or account security breaches.
    - **Auto-Routing**: Triggered when `confidence_score >= 0.85`.
    - **Manual Review**: Triggered for ambiguous tickets where `confidence_score < 0.60`.
    
    #### 🛠️ Tech Stack
    - **Frontend**: Streamlit (Premium Glassmorphism CSS)
    - **LLM**: Groq (LLaMA 3.3 / 3.1)
    - **Validation**: Pydantic v2
    - **Visualization**: Plotly Express
    """)
