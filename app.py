import streamlit as st
import json
import sys
import os

# ── Path setup ─────────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from router import route
from utils.audit import run_audit
from utils.equity import check_equity

# ══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG & PINK THEME
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="PCOS Clinical Decision Support",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
/* ── Pink palette ── */
:root {
    --pink-dark:   #9D2862;
    --pink-mid:    #C2185B;
    --pink-soft:   #E91E8C;
    --pink-pale:   #FCE4EC;
    --pink-border: #F48FB1;
    --pink-btn:    #AD1457;
}

/* Primary buttons */
div.stButton > button[kind="primary"],
div.stButton > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #AD1457, #C2185B) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    box-shadow: 0 2px 8px rgba(173,20,87,0.25) !important;
}
div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #880E4F, #AD1457) !important;
    box-shadow: 0 4px 14px rgba(173,20,87,0.35) !important;
}

/* Secondary buttons */
div.stButton > button {
    border-color: #F48FB1 !important;
    color: #AD1457 !important;
    border-radius: 8px !important;
}
div.stButton > button:hover {
    background: #FCE4EC !important;
    border-color: #AD1457 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #FCE4EC 0%, #FFF0F5 100%) !important;
    border-right: 2px solid #F48FB1 !important;
}
section[data-testid="stSidebar"] .stRadio label {
    color: #880E4F !important;
    font-weight: 500 !important;
}

/* Metrics */
div[data-testid="metric-container"] {
    background: #FFF0F5 !important;
    border: 1px solid #F48FB1 !important;
    border-radius: 10px !important;
    padding: 12px !important;
}
div[data-testid="metric-container"] label {
    color: #880E4F !important;
}

/* Expanders */
div[data-testid="stExpander"] details {
    border: 1px solid #F48FB1 !important;
    border-radius: 10px !important;
    background: #FFFBFE !important;
}
div[data-testid="stExpander"] summary {
    color: #AD1457 !important;
    font-weight: 600 !important;
}

/* Tabs */
div[data-testid="stTabs"] button {
    color: #AD1457 !important;
    font-weight: 500 !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    border-bottom-color: #AD1457 !important;
    color: #880E4F !important;
    font-weight: 700 !important;
}

/* Inputs */
div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] > div > div {
    border-color: #F48FB1 !important;
    border-radius: 8px !important;
}
div[data-testid="stNumberInput"] input:focus,
div[data-testid="stTextInput"] input:focus {
    border-color: #AD1457 !important;
    box-shadow: 0 0 0 2px rgba(173,20,87,0.15) !important;
}

/* Download button */
div.stDownloadButton > button {
    background: #FCE4EC !important;
    color: #AD1457 !important;
    border: 1px solid #F48FB1 !important;
    border-radius: 8px !important;
}

/* Divider */
hr { border-color: #F48FB1 !important; }

/* Info/success/warning/error banners — tint pink for info */
div[data-testid="stAlert"][kind="info"] {
    background: #FFF0F5 !important;
    border-left-color: #AD1457 !important;
}

/* Headers */
h1, h2, h3 { color: #880E4F !important; }

/* Badges */
.badge-phenotype {
    display: inline-block;
    background: linear-gradient(135deg, #AD1457, #E91E8C);
    color: white;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.1em;
    padding: 3px 12px;
    border-radius: 20px;
    text-transform: uppercase;
}
.badge-confidence {
    display: inline-block;
    background: #FCE4EC;
    color: #880E4F;
    font-size: 11px;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 20px;
    border: 1px solid #F48FB1;
}
.summary-box {
    background: linear-gradient(135deg, #FCE4EC, #FFF0F5);
    border: 1px solid #F48FB1;
    border-left: 4px solid #AD1457;
    border-radius: 10px;
    padding: 16px 18px;
    margin: 10px 0 16px 0;
    font-size: 14px;
    line-height: 1.65;
    color: #3C0A1E;
}
.pathway-step {
    background: white;
    border: 1px solid #F8BBD9;
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 8px;
    display: flex;
    gap: 12px;
    align-items: flex-start;
}
.step-num {
    background: linear-gradient(135deg, #AD1457, #E91E8C);
    color: white;
    border-radius: 50%;
    width: 24px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 11px;
    font-weight: 700;
    flex-shrink: 0;
}
.tag-pill {
    font-size: 10px;
    font-weight: 600;
    background: #FCE4EC;
    color: #880E4F;
    padding: 2px 8px;
    border-radius: 20px;
    border: 1px solid #F48FB1;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.tag-urgent {
    background: #FFF0F0;
    color: #C62828;
    border-color: #EF9A9A;
}
.equity-flag {
    background: #FFF8E1;
    border: 1px solid #FFD54F;
    border-left: 4px solid #F9A825;
    border-radius: 8px;
    padding: 12px 14px;
    margin-bottom: 8px;
    font-size: 13px;
    color: #4A3000;
}
.monitoring-card {
    background: #FFF0F5;
    border: 1px solid #F48FB1;
    border-radius: 10px;
    padding: 14px 16px;
}
.diff-row {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 8px 0;
    border-bottom: 1px solid #F8BBD9;
}
.diff-row:last-child { border-bottom: none; }
.ai-box {
    background: #FFFBFE;
    border: 1px solid #F48FB1;
    border-radius: 12px;
    padding: 18px 20px;
    margin-top: 10px;
}
.ai-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #AD1457;
    background: #FCE4EC;
    border: 1px solid #F48FB1;
    border-radius: 20px;
    padding: 2px 10px;
    display: inline-block;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
if "num_visits" not in st.session_state:
    st.session_state.num_visits = 2
if "audit_result" not in st.session_state:
    st.session_state.audit_result = None
if "router_result" not in st.session_state:
    st.session_state.router_result = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Hello! I'm here to help you think through PCOS diagnosis and diagnostic disparities. Ask me anything about Rotterdam criteria, phenotypes, or patient profiles."}
    ]

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR NAVIGATION
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🌸 PCOS Dx Support")
    st.markdown("---")
    view = st.radio(
        "Navigate",
        ["🔬 Phenotype Router", "📋 Diagnostic Audit", "⚠️ Disparity Alerts"],
        label_visibility="collapsed"
    )
    st.markdown("---")


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
PHENOTYPE_COLORS = {"A": "#AD1457", "B": "#C2185B", "C": "#E91E8C", "D": "#880E4F"}
CONF_ICONS = {"high": "✅ High confidence", "moderate": "⚠️ Moderate", "low": "🔴 Low — collect missing tests"}

def show_criterion(col, label, met, description):
    with col:
        if met:
            st.success(f"**{label}** ✓")
        else:
            st.error(f"**{label}** ✗")
        st.caption(description)

def render_pathway(pathway):
    for step in pathway:
        urgency_class = "tag-urgent" if step.get("urgency") == "high" else ""
        st.markdown(f"""
        <div class="pathway-step">
            <div class="step-num">{step['step']}</div>
            <div>
                <strong>{step['action']}</strong>
                <span class="tag-pill {urgency_class}" style="margin-left:8px;">{step['tag']}</span>
                <div style="font-size:12px;color:#555;margin-top:4px;line-height:1.5;">{step['detail']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def render_differentials(differentials):
    if not differentials:
        return
    for d in differentials:
        st.markdown(f"""
        <div class="diff-row">
            <div style="flex:1;">
                <strong style="font-size:13px;color:#880E4F;">{d['condition']}</strong>
                <span style="font-size:11px;background:#FCE4EC;color:#AD1457;padding:2px 8px;border-radius:20px;margin-left:8px;border:1px solid #F48FB1;">{d['test']}</span>
                <div style="font-size:12px;color:#555;margin-top:3px;">{d['reason']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def collect_visit_inputs(i, expanded=True):
    """Render visit input form and return the inputs dict."""
    with st.expander(f"Visit {i + 1}", expanded=expanded):
        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown("**Demographics**")
            age = st.number_input("Age (yrs)", min_value=15, max_value=50,
                                  value=None, placeholder="15–50", key=f"age_{i}")
            bmi = st.number_input("BMI (kg/m²)", min_value=10.0, max_value=60.0,
                                  value=None, placeholder="e.g. 24.5",
                                  format="%.1f", key=f"bmi_{i}")
            weight_kg = st.number_input("Weight (kg)", min_value=30.0, max_value=200.0,
                                        value=None, placeholder="optional",
                                        format="%.1f", key=f"weight_{i}")

        with c2:
            st.markdown("**Cycle**")
            cycle_str = st.selectbox(
                "Cycle regular?",
                ["— not recorded —", "Regular", "Irregular"],
                key=f"cycle_{i}"
            )
            cycle_regular = None if cycle_str == "— not recorded —" else (cycle_str == "Regular")
            cycle_days = st.number_input("Cycle length (days)", min_value=1, max_value=365,
                                         value=None, placeholder="e.g. 35", key=f"cdays_{i}")

            st.markdown("**Symptoms**")
            hirsutism      = st.checkbox("Hirsutism (excess hair)", key=f"hirs_{i}")
            skin_darkening = st.checkbox("Skin darkening", key=f"skin_{i}")
            pimples        = st.checkbox("Pimples / acne", key=f"pimples_{i}")
            weight_gain    = st.checkbox("Unexplained weight gain", key=f"wgain_{i}")
            hair_loss      = st.checkbox("Hair loss / thinning", key=f"hloss_{i}")

        with c3:
            st.markdown("**Lab values** (optional)")
            lh  = st.number_input("LH (mIU/mL)",  value=None, placeholder="optional", format="%.1f", key=f"lh_{i}")
            fsh = st.number_input("FSH (mIU/mL)", value=None, placeholder="optional", format="%.1f", key=f"fsh_{i}")
            amh = st.number_input("AMH (ng/mL)",  value=None, placeholder="optional", format="%.1f", key=f"amh_{i}")
            tsh = st.number_input("TSH (mIU/L)",  value=None, placeholder="optional", format="%.2f", key=f"tsh_{i}")
            rbs = st.number_input("RBS (mg/dL)",  value=None, placeholder="optional", format="%.1f", key=f"rbs_{i}")

            st.markdown("**Ultrasound** (optional)")
            fcl = st.number_input("Follicles — left ovary",  value=None, placeholder="count", min_value=0, key=f"fcl_{i}")
            fcr = st.number_input("Follicles — right ovary", value=None, placeholder="count", min_value=0, key=f"fcr_{i}")

    return {
        "age": age, "bmi": bmi, "weight_kg": weight_kg,
        "cycle_regular": cycle_regular, "cycle_length_days": cycle_days,
        "hirsutism": hirsutism, "skin_darkening": skin_darkening,
        "pimples": pimples, "weight_gain": weight_gain, "hair_loss": hair_loss,
        "lh_miu_ml": lh, "fsh_miu_ml": fsh, "amh_ng_ml": amh,
        "tsh_miu_l": tsh, "rbs_mg_dl": rbs,
        "follicle_count_l": int(fcl) if fcl is not None else None,
        "follicle_count_r": int(fcr) if fcr is not None else None,
    }


# ══════════════════════════════════════════════════════════════════════════════
# VIEW 1 — PHENOTYPE ROUTER
# ══════════════════════════════════════════════════════════════════════════════
if view == "🔬 Phenotype Router":
    st.markdown("## 🔬 Phenotype Router")
    st.caption("Single-visit assessment using the trained Random Forest model + Rotterdam routing engine.")

    inputs = collect_visit_inputs(0, expanded=True)

    if st.button("🌸 Analyse Patient", type="primary", use_container_width=True):
        if not inputs["age"] or not inputs["bmi"]:
            st.error("Age and BMI are required to run the analysis.")
        else:
            with st.spinner("Running model + clinical router…"):
                try:
                    result = route(inputs)
                    st.session_state.router_result = result
                except Exception as e:
                    st.error(f"Model error: {e}")
                    st.session_state.router_result = None

    st.divider()

    r = st.session_state.router_result
    if r is None:
        st.markdown("""
        <div style="text-align:center;padding:60px 20px;color:#AD1457;opacity:0.7;">
            <div style="font-size:48px;margin-bottom:12px;">🌸</div>
            <div style="font-size:20px;font-weight:600;margin-bottom:8px;">No Assessment Yet</div>
            <div style="font-size:13px;max-width:320px;margin:0 auto;line-height:1.6;">
                Enter patient data above and click Analyse Patient. The model will classify phenotype,
                generate a care pathway, and flag any equity concerns.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # ── Adolescent banner
        if r["is_adolescent"]:
            st.info(
                "**Adolescent diagnostic track active.** Age ≤ 21 — per 2023 guidelines, "
                "BOTH oligo/amenorrhoea AND hyperandrogenism must be simultaneously confirmed. "
                "Polycystic morphology alone is insufficient."
            )

        # ── Equity flags
        if r["equity_flags"]:
            for flag in r["equity_flags"]:
                st.markdown(f'<div class="equity-flag">⚑ <strong>Underdiagnosis Risk:</strong> {flag}</div>', unsafe_allow_html=True)

        # ── Summary
        st.markdown(f'<div class="summary-box">{r["summary"]}</div>', unsafe_allow_html=True)

        # ── Top metrics
        prob_pct = round(r["pcos_probability"] * 100)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("PCOS Probability", f"{prob_pct}%")
        m2.metric("Result", "Positive" if r["pcos_positive"] else "Unlikely")
        m3.metric("Phenotype", r["phenotype"] if r["phenotype"] not in ("No PCOS","insufficient_data") else "—")
        m4.metric("Confidence", r["confidence_level"].capitalize())

        # ── Rotterdam criteria
        st.markdown("#### Rotterdam Criteria")
        c_o, c_h, c_p = st.columns(3)
        show_criterion(c_o, "O", r["criteria_met"]["O"], "Oligo/anovulation")
        show_criterion(c_h, "H", r["criteria_met"]["H"], "Hyperandrogenism")
        show_criterion(c_p, "P", r["criteria_met"]["P"], "Polycystic ovaries")

        if r.get("_rotterdam_floor_applied"):
            st.caption("ℹ️ Rotterdam floor applied: ≥2 criteria met → probability raised to 50% per consensus.")

        st.divider()

        # ── Phenotype card + tabs
        ph = r["phenotype"]
        if ph not in ("No PCOS", "insufficient_data"):
            col_ph, col_badge = st.columns([5, 1])
            with col_ph:
                st.markdown(f"#### {r.get('phenotype_name', ph)}")
                st.markdown(f"*{r.get('phenotype_desc', '')}*")
            with col_badge:
                st.markdown(f'<span class="badge-phenotype">Phenotype {ph}</span>', unsafe_allow_html=True)
        else:
            st.markdown(f"#### {r.get('phenotype_name', 'Insufficient data')}")
            st.markdown(f"*{r.get('phenotype_desc', '')}*")

        tab1, tab2, tab3, tab4 = st.tabs(["📋 Care Pathway", "🔬 Differentials", "📅 Monitoring", "📊 Features"])

        with tab1:
            render_pathway(r.get("pathway", []))

        with tab2:
            diffs = r.get("differentials", [])
            if diffs:
                render_differentials(diffs)
            else:
                st.caption("No specific differentials listed for this pathway.")

        with tab3:
            mon = r.get("monitoring", {})
            if mon:
                st.markdown(f'<div class="monitoring-card">', unsafe_allow_html=True)
                st.markdown(f"**Frequency:** {mon.get('frequency','—')}")
                if mon.get("tests"):
                    st.markdown(f"**Tests:** {', '.join(mon['tests'])}")
                if mon.get("intensify_if"):
                    st.markdown(f"**Intensify if:** {mon['intensify_if']}")
                if mon.get("long_term_risks"):
                    st.markdown(f"**Long-term risks:** {', '.join(mon['long_term_risks'])}")
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.caption("No monitoring plan available.")

        with tab4:
            feats = r.get("top_features", [])
            if feats:
                st.caption("Model feature importances — shows which inputs most influenced this prediction.")
                for f in feats:
                    label = f["feature"]
                    weight = f["weight"]
                    direction = f["direction"]
                    icon = "↑" if direction == "up" else "↓"
                    color = "#C62828" if direction == "up" else "#2E7D32"
                    bar_pct = round(weight * 100 / max(feats[0]["weight"], 0.0001))
                    st.markdown(f"""
                    <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
                        <span style="font-size:11px;color:#555;width:180px;flex-shrink:0;">{label}</span>
                        <div style="flex:1;height:6px;background:#F8BBD9;border-radius:3px;overflow:hidden;">
                            <div style="width:{bar_pct}%;height:100%;background:{color};border-radius:3px;"></div>
                        </div>
                        <span style="font-size:11px;font-weight:600;color:{color};width:55px;text-align:right;">{icon} {direction}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.caption("No feature data available.")

        # ── Missing tests
        if r.get("missing_tests"):
            st.divider()
            st.markdown("#### 🔎 Tests That Would Improve Confidence")
            for t in r["missing_tests"]:
                st.markdown(f"⚬ {t}")

        # ── Clinical AI Commentary
        st.divider()
        st.markdown('<div class="ai-box"><span class="ai-label">Clinical AI</span>', unsafe_allow_html=True)
        st.markdown("**Clinical Commentary**")

        import anthropic

        summary_text = r.get("summary", "")
        ph_name = r.get("phenotype_name", ph)
        ph_desc = r.get("phenotype_desc", "")
        criteria = r["criteria_met"]
        equity = r.get("equity_flags", [])
        inps = inputs

        prompt = f"""You are a clinical decision support system specialising in PCOS. A patient has just been assessed. Provide a concise clinical commentary (3–4 short paragraphs) covering:
1. What the phenotype classification means clinically and its severity
2. Key biological mechanisms explaining the patient's specific symptom/lab pattern
3. The most important immediate clinical priorities
4. Any differential diagnoses that should be ruled out given this presentation

Patient data:
- Age: {inps.get('age','?')}, BMI: {inps.get('bmi','?')}
- Cycle regular: {inps.get('cycle_regular','?')}, Cycle length: {inps.get('cycle_length_days','?')} days
- Symptoms: hirsutism={inps.get('hirsutism',False)}, skin_darkening={inps.get('skin_darkening',False)}, pimples={inps.get('pimples',False)}, weight_gain={inps.get('weight_gain',False)}
- LH: {inps.get('lh_miu_ml','not measured')}, FSH: {inps.get('fsh_miu_ml','not measured')}, AMH: {inps.get('amh_ng_ml','not measured')}
- Follicles L/R: {inps.get('follicle_count_l','?')}/{inps.get('follicle_count_r','?')}
- PCOS probability: {round(r['pcos_probability']*100)}%
- Phenotype: {ph} — {ph_name}
- Rotterdam criteria — O: {criteria['O']}, H: {criteria['H']}, P: {criteria['P']}
- Equity flags: {'; '.join(equity) if equity else 'none'}
- Adolescent track: {r['is_adolescent']}

Write in a tone appropriate for a clinician. Be specific, evidence-based, and clinically actionable. Do not use bullet points — use short paragraphs only. Keep it under 300 words."""

        try:
            client = anthropic.Anthropic()
            with st.spinner("Generating clinical commentary…"):
                with client.messages.stream(
                    model="claude-sonnet-4-20250514",
                    max_tokens=500,
                    messages=[{"role": "user", "content": prompt}]
                ) as stream:
                    commentary = stream.get_final_text()
            st.markdown(commentary)
        except Exception as e:
            st.caption(f"AI commentary unavailable: {e}")

        st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# VIEW 2 — DIAGNOSTIC AUDIT
# ══════════════════════════════════════════════════════════════════════════════
elif view == "📋 Diagnostic Audit":
    st.markdown("## 📋 Diagnostic Debt Tracker")
    st.caption("Log a patient's visit history to identify where PCOS could have been diagnosed earlier. Each visit is checked against Rotterdam criteria to reveal missed opportunities.")

    col_add, col_remove, _ = st.columns([1, 1, 4])
    with col_add:
        if st.button("＋ Add visit"):
            st.session_state.num_visits += 1
    with col_remove:
        if st.button("－ Remove last") and st.session_state.num_visits > 1:
            st.session_state.num_visits -= 1

    st.divider()

    visit_inputs = []
    for i in range(st.session_state.num_visits):
        inp = collect_visit_inputs(i, expanded=(i < 2))
        visit_inputs.append(inp)

    st.divider()

    if st.button("🔍 Run Forensic Audit", type="primary", use_container_width=True):
        if st.session_state.num_visits < 2:
            st.warning("Add at least 2 visits to run an audit.")
        else:
            with st.spinner("Running forensic audit…"):
                visit_results = []
                for i, inp in enumerate(visit_inputs):
                    try:
                        res = route(inp)
                    except Exception:
                        from utils.predict import mock_predict
                        res = mock_predict(inp)
                    res["visit"] = i + 1
                    res["inputs"] = inp
                    visit_results.append(res)

                report = run_audit(visit_results)
                st.session_state.audit_result = (report, visit_results)

    # ── Audit results
    if st.session_state.audit_result:
        report, visit_results = st.session_state.audit_result
        summary = report["patient_summary"]

        st.subheader("Audit Report")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Visits Analysed", summary["visits_analysed"])
        m2.metric("Visits Flagged +ve", summary["total_flagged_visits"])
        m3.metric("Missed Opportunities", summary["missed_opportunities"],
                  delta="⚠ review" if summary["missed_opportunities"] > 0 else None,
                  delta_color="inverse")
        m4.metric("First Positive Visit",
                  f"Visit {summary['first_positive_visit']}" if summary["first_positive_visit"] else "None")

        if summary["missed_opportunities"] > 0:
            missed = summary["missed_opportunity_visits"]
            visits_str = ", ".join(f"Visit {m['visit']}" for m in missed)
            st.error(
                f"⚑ **Missed Diagnostic Opportunity Detected.** Rotterdam criteria first met at "
                f"Visit {summary['first_positive_visit']}, but {summary['missed_opportunities']} "
                f"prior visit(s) showed partial criteria ({visits_str}). These may represent "
                f"missed diagnosis opportunities."
            )
        else:
            st.success("✓ No significant missed diagnostic opportunity identified in this visit sequence.")

        st.subheader("Visit Timeline")
        for v in visit_results:
            cm = v["criteria_met"]
            score = sum(cm.values())
            prob = v["pcos_probability"]

            if v["pcos_positive"]:
                icon, color_label = "🔴", "red"
            elif score == 1:
                icon, color_label = "🟡", "orange"
            else:
                icon, color_label = "🟢", "green"

            with st.container(border=True):
                col_icon, col_main, col_criteria = st.columns([0.3, 2, 2])
                with col_icon:
                    st.markdown(f"### {icon}")
                    st.caption(f"Visit {v['visit']}")
                with col_main:
                    ph = v.get("phenotype", "—")
                    conf = v.get("confidence_level", "—")
                    st.markdown(f"**p(PCOS) = {prob:.2f}** &nbsp;·&nbsp; Phenotype: `{ph}` &nbsp;·&nbsp; Confidence: `{conf}`")
                    if v["pcos_positive"]:
                        st.error("Rotterdam criteria met (≥2) — PCOS positive")
                    elif score == 1:
                        st.warning("1 criterion met — monitor closely")
                    else:
                        st.success("No criteria met at this visit")
                    if v.get("missing_tests"):
                        st.caption(f"Missing tests: {', '.join(v['missing_tests'])}")
                    if v.get("equity_flags"):
                        st.caption(f"Equity flags: {len(v['equity_flags'])} flag(s)")
                    if v.get("is_adolescent"):
                        st.caption("⚠️ Adolescent — separate diagnostic track applies")
                with col_criteria:
                    c_o, c_h, c_p = st.columns(3)
                    show_criterion(c_o, "O", cm["O"], "Oligo/anovulation")
                    show_criterion(c_h, "H", cm["H"], "Hyperandrogenism")
                    show_criterion(c_p, "P", cm["P"], "Polycystic ovaries")

        # ── Criteria pattern
        st.subheader("Criteria Pattern Across All Visits")
        pattern = summary["criteria_pattern"]
        n = summary["visits_analysed"]
        p1, p2, p3 = st.columns(3)
        p1.metric("O met in visits", f"{pattern['O_visit_count']} / {n}")
        p2.metric("H met in visits", f"{pattern['H_visit_count']} / {n}")
        p3.metric("P met in visits", f"{pattern['P_visit_count']} / {n}")

        # ── AI audit commentary
        st.divider()
        st.markdown('<div class="ai-box"><span class="ai-label">Clinical AI</span>', unsafe_allow_html=True)
        st.markdown("**Audit Commentary**")

        visit_summary_text = " ".join([
            f"Visit {v['visit']}: O={v['criteria_met']['O']}, H={v['criteria_met']['H']}, P={v['criteria_met']['P']} "
            f"({sum(v['criteria_met'].values())}/3 met). Diagnosis: PCOS positive={v['pcos_positive']}."
            for v in visit_results
        ])
        missed_opps = summary["missed_opportunities"]
        first_pos = summary["first_positive_visit"]

        audit_prompt = f"""You are a clinical quality improvement tool analysing a patient's PCOS diagnostic journey.

Visit history: {visit_summary_text}

Audit finding: {missed_opps} missed diagnostic opportunity/ies. First visit meeting ≥2 Rotterdam criteria: Visit {first_pos}.

Write a concise clinical audit commentary (2–3 paragraphs) that:
1. Explains what pattern the visit history reveals and why diagnosis was delayed (or not)
2. Identifies which specific symptom combination at which visit should have triggered a PCOS workup
3. Gives 1–2 systemic recommendations to prevent this pattern from recurring

Be specific and clinical. Avoid generic statements. Under 250 words. No bullet points."""

        try:
            import anthropic
            client = anthropic.Anthropic()
            with st.spinner("Generating audit commentary…"):
                with client.messages.stream(
                    model="claude-sonnet-4-20250514",
                    max_tokens=400,
                    messages=[{"role": "user", "content": audit_prompt}]
                ) as stream:
                    audit_commentary = stream.get_final_text()
            st.markdown(audit_commentary)
        except Exception as e:
            st.caption(f"AI commentary unavailable: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

        # ── JSON export
        st.divider()
        st.subheader("Output JSON")
        st.caption("Share with teammates consuming the audit schema.")
        output_json = {
            "patient_summary": summary,
            "visits": [{k: v for k, v in visit.items() if k != "inputs"} for visit in visit_results]
        }
        st.json(output_json)
        st.download_button(
            label="⬇ Download JSON",
            data=json.dumps(output_json, indent=2),
            file_name="pcos_audit_output.json",
            mime="application/json",
        )


# ══════════════════════════════════════════════════════════════════════════════
# VIEW 3 — DISPARITY ALERTS
# ══════════════════════════════════════════════════════════════════════════════
elif view == "⚠️ Disparity Alerts":
    st.markdown("## ⚠️ Diagnostic Disparity Alert System")
    st.caption("Cross-reference a patient profile against known underdiagnosis patterns. Surfaces contextual warnings at the moment they can change clinical decisions.")

    with st.expander("Patient Profile", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            eq_age = st.number_input("Age", min_value=15, max_value=50, value=None, placeholder="e.g. 19", key="eq_age")
            eq_bmi = st.number_input("BMI", min_value=10.0, max_value=60.0, value=None, placeholder="e.g. 21.4", format="%.1f", key="eq_bmi")
        with c2:
            eq_ethnicity = st.selectbox("Ethnicity", [
                "Unknown", "Black / African American", "South Asian",
                "East Asian / Southeast Asian", "Hispanic / Latina",
                "White / European", "Middle Eastern / North African", "Other / Mixed"
            ], key="eq_ethn")
            eq_insurance = st.selectbox("Insurance status", [
                "Unknown", "Private insurance", "Public / Medicaid", "Charity care / Uninsured"
            ], key="eq_ins")
        with c3:
            eq_visits = st.number_input("Prior visits without diagnosis", min_value=0, value=None, placeholder="e.g. 3", key="eq_vis")
            eq_complaint = st.selectbox("Primary complaint", [
                "— select —", "Irregular periods", "Acne / excess hair",
                "Weight gain", "Fertility concerns", "Fatigue / mood", "Other"
            ], key="eq_comp")

        eq_syms = st.multiselect(
            "Symptoms present",
            ["Irregular periods", "Excess hair growth", "Acne", "Weight gain",
             "Lean / normal BMI with PCOS features", "Age ≤ 21"],
            key="eq_syms"
        )

    if st.button("🌸 Evaluate Disparity Risk", type="primary", use_container_width=True):
        # Build equity inputs from form
        eq_inputs = {
            "age":                             eq_age,
            "bmi":                             eq_bmi,
            "ethnicity":                       eq_ethnicity if eq_ethnicity != "Unknown" else None,
            "insurance_status":                eq_insurance if eq_insurance != "Unknown" else None,
            "prior_visits_without_diagnosis":  eq_visits,
            "cycle_regular":                   "Irregular periods" not in eq_syms,
            "hirsutism":                       "Excess hair growth" in eq_syms,
            "skin_darkening":                  False,
            "pimples":                         "Acne" in eq_syms,
            "weight_gain":                     "Weight gain" in eq_syms,
        }

        # Call equity.py
        equity_results = check_equity(eq_inputs)

        # Convert to (level, label, text) tuples for rendering
        risks = [(f["level"], f["label"], f["explanation"]) for f in equity_results]

        # Compute overall risk score
        weight_map = {"high": 35, "medium": 18, "low": 10}
        overall_risk = min(100, sum(weight_map.get(f["level"], 0) for f in equity_results))

        if not risks:
            st.success("✓ No significant underdiagnosis risk factors identified for this profile. Continue standard diagnostic pathway.")
        else:
            bar_color = "#C62828" if overall_risk >= 60 else ("#E65100" if overall_risk >= 35 else "#2E7D32")
            risk_label = "High" if overall_risk >= 60 else ("Moderate" if overall_risk >= 35 else "Low")

            m1, m2 = st.columns([2, 1])
            with m1:
                st.markdown(f"**Overall underdiagnosis risk: {risk_label} ({overall_risk}%)**")
                st.progress(overall_risk / 100)
            with m2:
                high_count = sum(1 for r in risks if r[0] == "high")
                st.metric("High-risk flags", high_count)

            st.markdown("#### Risk Flags")
            for level, label, text in risks:
                color_map = {"high": "#C62828", "medium": "#E65100", "low": "#2E7D32"}
                bg_map = {"high": "#FFEBEE", "medium": "#FFF3E0", "low": "#E8F5E9"}
                bd_map = {"high": "#EF9A9A", "medium": "#FFCC80", "low": "#A5D6A7"}
                c = color_map[level]; bg = bg_map[level]; bd = bd_map[level]
                st.markdown(f"""
                <div style="background:{bg};border:1px solid {bd};border-left:4px solid {c};border-radius:8px;padding:12px 14px;margin-bottom:8px;">
                    <div style="font-size:10px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;color:{c};margin-bottom:4px;">{level} risk</div>
                    <div style="font-weight:600;font-size:13px;margin-bottom:5px;">{label}</div>
                    <div style="font-size:12px;color:#333;line-height:1.55;">{text}</div>
                </div>
                """, unsafe_allow_html=True)

            st.warning(
                "**Clinical action:** This patient matches a historically underdiagnosed profile. "
                "Consider ordering confirmatory tests (LH, AMH, pelvic ultrasound) before ruling out PCOS, "
                "even if individual symptoms appear sub-threshold."
            )

    # ── Clinical AI Chat
    st.divider()
    st.markdown('<div class="ai-box"><span class="ai-label">Clinical AI</span>', unsafe_allow_html=True)
    st.markdown("**Ask the Clinical AI**")
    st.caption("Ask about diagnostic disparities, Rotterdam criteria, or specific patient profiles.")

    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            st.markdown(f"""<div style="background:#FFF0F5;border:1px solid #F48FB1;border-radius:8px;padding:10px 13px;font-size:13px;line-height:1.6;margin-bottom:6px;">{msg['content']}</div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div style="background:#FCE4EC;border:1px solid #F48FB1;border-radius:8px;padding:10px 13px;font-size:13px;line-height:1.6;margin-bottom:6px;text-align:right;color:#880E4F;">{msg['content']}</div>""", unsafe_allow_html=True)

    chat_input = st.text_input("Your question", placeholder="e.g. Why are Black women underdiagnosed with PCOS?", key="chat_in", label_visibility="collapsed")

    if st.button("Send 🌸", key="chat_send"):
        if chat_input.strip():
            st.session_state.chat_history.append({"role": "user", "content": chat_input})

            system_prompt = """You are a clinical expert on PCOS diagnostic disparities. You help clinicians understand why certain populations are underdiagnosed, how to correct for documented biases, and how to apply equity-aware diagnostic practice.

Be concise (under 200 words per response), evidence-based, and clinically actionable. Cite specific statistics where relevant. Never give personal medical advice — you're advising clinicians."""

            try:
                import anthropic
                client = anthropic.Anthropic()
                messages_for_api = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.chat_history
                ]
                with st.spinner("Thinking…"):
                    with client.messages.stream(
                        model="claude-sonnet-4-20250514",
                        max_tokens=400,
                        system=system_prompt,
                        messages=messages_for_api
                    ) as stream:
                        reply = stream.get_final_text()
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.session_state.chat_history.append({"role": "assistant", "content": f"Connection error: {e}"})

            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)
