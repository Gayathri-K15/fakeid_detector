"""
IDGuard AI – Fake ID Card Detector
Streamlit dark-themed cybersecurity dashboard MVP.
"""

from __future__ import annotations

import html
import io
import json
from typing import Any

import streamlit as st
from PIL import Image

from detector import (
    generate_demo_card_image,
    get_demo_presets,
    load_database,
    verify_id_card,
)

DISCLAIMER_TEXT = (
    "This is a demonstration prototype and does not authenticate official government IDs."
)

NAV_OPTIONS = [
    "🔍 Verify ID Card",
    "🧪 Demo Scenarios",
    "📜 Session History",
    "🗄️ Reference Registry",
    "ℹ️ Engine & Privacy",
]


def inject_cyber_theme() -> None:
    """Apply dark cybersecurity dashboard styling."""
    st.markdown(
        """
        <style>
        /* Global dark SOC theme */
        .stApp {
            background: radial-gradient(circle at top right, #0f1c3a 0%, #070b14 55%, #05080f 100%);
            color: #e2e8f0;
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0b1120 0%, #070b14 100%);
            border-right: 1px solid rgba(56, 189, 248, 0.18);
        }
        section[data-testid="stSidebar"] * {
            color: #cbd5e1;
        }
        h1, h2, h3, h4 {
            color: #f8fafc !important;
            letter-spacing: -0.01em;
        }
        .cyber-header {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(17, 34, 64, 0.88));
            border: 1px solid rgba(0, 245, 212, 0.28);
            border-radius: 14px;
            padding: 1.15rem 1.4rem;
            margin-bottom: 1rem;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
        }
        .cyber-badge {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            padding: 0.22rem 0.6rem;
            border-radius: 999px;
            background: rgba(0, 245, 212, 0.12);
            color: #00f5d4;
            border: 1px solid rgba(0, 245, 212, 0.35);
            margin-bottom: 0.45rem;
        }
        .disclaimer-banner {
            background: rgba(245, 158, 11, 0.1);
            border: 1px solid rgba(245, 158, 11, 0.38);
            border-left: 4px solid #f59e0b;
            color: #fde68a;
            padding: 0.65rem 1rem;
            border-radius: 8px;
            font-size: 0.88rem;
            margin-bottom: 1.1rem;
        }
        .panel-card {
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 12px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.9rem;
        }
        .verdict-card {
            border-radius: 14px;
            padding: 1.15rem 1.3rem;
            margin-bottom: 1rem;
            border: 1px solid rgba(255, 255, 255, 0.14);
        }
        .verdict-genuine {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.18), rgba(6, 78, 59, 0.32));
            border-color: rgba(16, 185, 129, 0.55);
        }
        .verdict-suspicious {
            background: linear-gradient(135deg, rgba(245, 158, 11, 0.18), rgba(120, 53, 15, 0.32));
            border-color: rgba(245, 158, 11, 0.55);
        }
        .verdict-fake {
            background: linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(127, 29, 29, 0.36));
            border-color: rgba(239, 68, 68, 0.6);
        }
        .verdict-label {
            font-size: 0.76rem;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #cbd5e1;
        }
        .verdict-title {
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.15;
            margin-top: 0.15rem;
        }
        .risk-bar-track {
            width: 100%;
            height: 14px;
            background: #0f172a;
            border-radius: 999px;
            border: 1px solid rgba(148, 163, 184, 0.25);
            overflow: hidden;
            margin: 0.45rem 0 0.35rem 0;
        }
        .risk-bar-fill {
            height: 100%;
            border-radius: 999px;
            transition: width 0.3s ease;
        }
        .metric-box {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(56, 189, 248, 0.2);
            border-radius: 10px;
            padding: 0.7rem 0.85rem;
            text-align: center;
        }
        .metric-val {
            font-size: 1.35rem;
            font-weight: 700;
            color: #f8fafc;
        }
        .metric-lbl {
            font-size: 0.75rem;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .check-item {
            padding: 0.5rem 0.75rem;
            border-radius: 8px;
            margin-bottom: 0.45rem;
            font-size: 0.88rem;
            line-height: 1.35;
        }
        .check-pass {
            background: rgba(16, 185, 129, 0.1);
            border-left: 3px solid #10b981;
            color: #d1fae5;
        }
        .check-fail {
            background: rgba(239, 68, 68, 0.12);
            border-left: 3px solid #ef4444;
            color: #fee2e2;
        }
        .check-warn {
            background: rgba(245, 158, 11, 0.12);
            border-left: 3px solid #f59e0b;
            color: #fef3c7;
        }
        .reason-item {
            background: rgba(30, 41, 59, 0.65);
            border-left: 3px solid #38bdf8;
            padding: 0.5rem 0.75rem;
            border-radius: 8px;
            margin-bottom: 0.45rem;
            font-size: 0.88rem;
            color: #e2e8f0;
        }
        .stTextInput input {
            background-color: #0b1220 !important;
            color: #f1f5f9 !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
        }
        .stButton > button {
            border-radius: 8px;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    """Initialize transient session state without persisting anything to disk."""
    defaults: dict[str, Any] = {
        "nav_page": NAV_OPTIONS[0],
        "history": [],
        "latest_result": None,
        "form_full_name": "",
        "form_id_number": "",
        "form_institution_name": "",
        "form_dob": "",
        "form_expiry": "",
        "demo_image_bytes": None,
        "demo_image_name": None,
        "active_demo_label": None,
        "uploader_nonce": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def apply_demo_preset(preset_name: str, auto_verify: bool = True, redirect_home: bool = False) -> None:
    """Populate form fields and in-memory synthetic card image for a demo scenario."""
    presets = get_demo_presets()
    preset = presets[preset_name]

    st.session_state["form_full_name"] = preset["full_name"]
    st.session_state["form_id_number"] = preset["id_number"]
    st.session_state["form_institution_name"] = preset["institution_name"]
    st.session_state["form_dob"] = preset["date_of_birth"]
    st.session_state["form_expiry"] = preset["expiry_date"]
    st.session_state["active_demo_label"] = preset_name
    st.session_state["uploader_nonce"] += 1

    if preset.get("include_image", True):
        demo_bytes = generate_demo_card_image(
            full_name=preset["full_name"],
            id_number=preset["id_number"],
            institution_name=preset["institution_name"],
            date_of_birth=preset["date_of_birth"],
            expiry_date=preset["expiry_date"],
            accent_hex=preset.get("accent_hex", "#00F5D4"),
            badge_label=preset.get("badge_label", "SYNTHETIC DEMO CARD"),
        )
        st.session_state["demo_image_bytes"] = demo_bytes
        st.session_state["demo_image_name"] = f"demo_{preset['id_number']}.png"
    else:
        st.session_state["demo_image_bytes"] = None
        st.session_state["demo_image_name"] = None

    if auto_verify:
        result = verify_id_card(
            full_name=st.session_state["form_full_name"],
            id_number=st.session_state["form_id_number"],
            institution_name=st.session_state["form_institution_name"],
            date_of_birth=st.session_state["form_dob"],
            expiry_date=st.session_state["form_expiry"],
            image_bytes=st.session_state["demo_image_bytes"],
            image_filename=st.session_state["demo_image_name"],
        )
        result["source_mode"] = f"Demo: {preset_name}"
        st.session_state["latest_result"] = result
        st.session_state["history"].insert(0, result)

    if redirect_home:
        st.session_state["nav_page"] = NAV_OPTIONS[0]


def reset_inputs() -> None:
    """Clear current form fields, active demo image, and active result."""
    st.session_state["form_full_name"] = ""
    st.session_state["form_id_number"] = ""
    st.session_state["form_institution_name"] = ""
    st.session_state["form_dob"] = ""
    st.session_state["form_expiry"] = ""
    st.session_state["demo_image_bytes"] = None
    st.session_state["demo_image_name"] = None
    st.session_state["active_demo_label"] = None
    st.session_state["latest_result"] = None
    st.session_state["uploader_nonce"] += 1


def clear_history() -> None:
    """Purge transient session history."""
    st.session_state["history"] = []


def get_risk_visuals(classification: str, risk_score: int) -> tuple[str, str, str]:
    """Return CSS class, accent color, and human-readable risk tier."""
    if classification == "GENUINE":
        return "verdict-genuine", "#10B981", "LOW RISK"
    if classification == "SUSPICIOUS":
        return "verdict-suspicious", "#F59E0B", "MODERATE RISK"
    return "verdict-fake", "#EF4444", "CRITICAL RISK"


def render_header() -> None:
    """Render top SOC banner and mandatory prototype disclaimer."""
    st.markdown(
        """
        <div class="cyber-header">
            <div class="cyber-badge">IDGuard AI • Rule-Based Threat Verification Engine</div>
            <h1 style="margin:0; font-size: 1.9rem;">🛡️ IDGuard AI — Fake ID Card Detector</h1>
            <p style="margin:0.35rem 0 0 0; color:#94a3b8; font-size:0.95rem;">
                Real-time credential validation combining deterministic identity rules, registry cross-matching,
                and in-memory image inspection.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="disclaimer-banner">⚠️ <strong>Prototype Disclaimer:</strong> {html.escape(DISCLAIMER_TEXT)}</div>',
        unsafe_allow_html=True,
    )


def render_analysis_dashboard(result: dict[str, Any], key_prefix: str = "main") -> None:
    """Render the classification, risk indicator, checks, reasons, and JSON report download."""
    classification = result["classification"]
    risk_score = int(result["risk_score"])
    css_class, accent, risk_tier = get_risk_visuals(classification, risk_score)

    icon_map = {"GENUINE": "✅", "SUSPICIOUS": "⚠️", "FAKE": "🚨"}
    icon = icon_map.get(classification, "🔍")

    st.markdown(
        f"""
        <div class="verdict-card {css_class}">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.8rem;">
                <div>
                    <div class="verdict-label">Final Classification</div>
                    <div class="verdict-title" style="color:{accent};">{icon} {classification}</div>
                </div>
                <div style="text-align:right;">
                    <div class="verdict-label">Risk Score</div>
                    <div style="font-size:2rem; font-weight:800; color:#f8fafc;">
                        {risk_score}<span style="font-size:1rem; color:#94a3b8;"> / 100</span>
                    </div>
                    <div style="font-size:0.75rem; font-weight:700; color:{accent}; letter-spacing:0.08em;">
                        {risk_tier}
                    </div>
                </div>
            </div>
            <div class="risk-bar-track">
                <div class="risk-bar-fill" style="width:{risk_score}%; background:{accent};"></div>
            </div>
            <div style="display:flex; justify-content:space-between; font-size:0.75rem; color:#94a3b8;">
                <span>0 (Trusted)</span>
                <span>50 (Inconclusive)</span>
                <span>100 (High Fraud Signal)</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # KPI strip
    summary = result["summary"]
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val" style="color:#10B981;">{summary["passed_count"]}</div><div class="metric-lbl">Passed</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val" style="color:#EF4444;">{summary["failed_count"]}</div><div class="metric-lbl">Failed</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="metric-box"><div class="metric-val" style="color:#F59E0B;">{summary["warning_count"]}</div><div class="metric-lbl">Warnings</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        match_lbl = "MATCHED" if summary["registry_matched"] else "NONE"
        match_col = "#38BDF8" if summary["registry_matched"] else "#94A3B8"
        st.markdown(
            f'<div class="metric-box"><div class="metric-val" style="color:{match_col}; font-size:1.05rem; padding-top:0.2rem;">{match_lbl}</div><div class="metric-lbl">Registry ID</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")

    # Detailed Reasons
    st.markdown("#### 🧠 Detailed Reasons")
    if result["reasons"]:
        for reason in result["reasons"]:
            st.markdown(
                f'<div class="reason-item">• {html.escape(reason)}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.info("No anomaly reasons recorded.")

    # Warning Messages
    if result["warnings"]:
        st.markdown("#### ⚠️ Warning Messages")
        for warn in result["warnings"]:
            st.markdown(
                f'<div class="check-item check-warn">⚠️ {html.escape(warn)}</div>',
                unsafe_allow_html=True,
            )

    # Passed & Failed Checks
    c_pass, c_fail = st.columns(2)
    with c_pass:
        st.markdown("#### ✅ Passed Checks")
        if result["passed_checks"]:
            for chk in result["passed_checks"]:
                st.markdown(
                    f'<div class="check-item check-pass">✔ {html.escape(chk)}</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No checks passed.")

    with c_fail:
        st.markdown("#### ❌ Failed Checks")
        if result["failed_checks"]:
            for chk in result["failed_checks"]:
                st.markdown(
                    f'<div class="check-item check-fail">✖ {html.escape(chk)}</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No failed checks.")

    # JSON Download Report
    report_json = json.dumps(result, indent=2)
    safe_id = (result["submitted_metadata"].get("id_number") or "unverified").replace(" ", "_")
    st.download_button(
        label="📥 Download JSON Verification Report",
        data=report_json,
        file_name=f"idguard_report_{safe_id}.json",
        mime="application/json",
        use_container_width=True,
        key=f"{key_prefix}_download_report",
    )


def render_verify_page() -> None:
    """Render the main Upload, Metadata Form, and Analysis Dashboard view."""
    presets = get_demo_presets()
    preset_names = list(presets.keys())

    # Compact Demo Mode toolbar right on the main screen for fast demoing
    with st.container():
        st.markdown("#### ⚡ Quick Demo Mode")
        d_col1, d_col2 = st.columns([3, 1.3])
        with d_col1:
            selected_preset = st.selectbox(
                "Select a synthetic scenario to prefill & verify:",
                options=preset_names,
                label_visibility="collapsed",
                key="quick_demo_select",
            )
        with d_col2:
            st.button(
                "🚀 Load & Analyze Demo",
                use_container_width=True,
                type="secondary",
                on_click=apply_demo_preset,
                args=(selected_preset, True, False),
            )

    st.divider()

    left_col, right_col = st.columns([1.0, 1.25], gap="large")

    with left_col:
        st.markdown("### 🪪 1. ID Card Upload & Metadata")

        uploaded_file = st.file_uploader(
            "Upload ID Card Image (JPG, JPEG, PNG)",
            type=["jpg", "jpeg", "png"],
            key=f"id_uploader_{st.session_state['uploader_nonce']}",
            help="Processed strictly in memory. Never saved to disk.",
        )

        active_image_bytes: bytes | None = None
        active_image_name: str | None = None

        if uploaded_file is not None:
            active_image_bytes = uploaded_file.getvalue()
            active_image_name = uploaded_file.name
            st.caption(f"Uploaded (in-memory only): `{active_image_name}`")
        elif st.session_state["demo_image_bytes"] is not None:
            active_image_bytes = st.session_state["demo_image_bytes"]
            active_image_name = st.session_state["demo_image_name"]
            st.caption(
                f"Demo Mode Synthetic Card: `{st.session_state['active_demo_label']}`"
            )

        if active_image_bytes is not None:
            try:
                pil_img = Image.open(io.BytesIO(active_image_bytes))
                st.image(pil_img, caption=active_image_name, use_container_width=True)
                st.caption(
                    f"Image Telemetry: `{pil_img.format}` • `{pil_img.size[0]}×{pil_img.size[1]}px` • "
                    f"`{round(len(active_image_bytes)/1024, 1)} KB` • Temporary RAM buffer"
                )
            except Exception as exc:
                st.error(f"Could not render uploaded image: {exc}")
        else:
            st.markdown(
                """
                <div class="panel-card" style="text-align:center; padding:1.6rem 1rem; border-style:dashed;">
                    <div style="font-size:1.8rem;">🪪</div>
                    <div style="color:#cbd5e1; font-weight:600; margin-top:0.35rem;">No ID Card Image Loaded</div>
                    <div style="color:#94a3b8; font-size:0.84rem; margin-top:0.2rem;">
                        Upload a JPG/JPEG/PNG file above or click <strong>Load &amp; Analyze Demo</strong>.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("#### Identity Details")
        st.text_input(
            "Full Name *",
            key="form_full_name",
            placeholder="e.g., Elena Vance",
        )
        st.text_input(
            "ID Number *",
            key="form_id_number",
            placeholder="e.g., IDG-2025-1042",
            help="Expected format: IDG-YYYY-NNNN (3 letters, 4 digits, 4 digits).",
        )
        st.text_input(
            "Institution Name *",
            key="form_institution_name",
            placeholder="e.g., CyberSec Institute",
        )
        d1, d2 = st.columns(2)
        with d1:
            st.text_input(
                "Date of Birth (YYYY-MM-DD) *",
                key="form_dob",
                placeholder="1999-04-18",
            )
        with d2:
            st.text_input(
                "Expiry Date (YYYY-MM-DD) *",
                key="form_expiry",
                placeholder="2028-12-31",
            )

        btn_run, btn_reset = st.columns([2, 1])
        with btn_run:
            run_clicked = st.button(
                "🛡️ Verify ID Card",
                type="primary",
                use_container_width=True,
            )
        with btn_reset:
            st.button(
                "🧹 Reset",
                use_container_width=True,
                on_click=reset_inputs,
            )

        if run_clicked:
            result = verify_id_card(
                full_name=st.session_state["form_full_name"],
                id_number=st.session_state["form_id_number"],
                institution_name=st.session_state["form_institution_name"],
                date_of_birth=st.session_state["form_dob"],
                expiry_date=st.session_state["form_expiry"],
                image_bytes=active_image_bytes,
                image_filename=active_image_name,
            )
            result["source_mode"] = (
                "Uploaded Image" if uploaded_file is not None else "Manual / Demo Form"
            )
            st.session_state["latest_result"] = result
            st.session_state["history"].insert(0, result)

    with right_col:
        st.markdown("### 📊 2. Security Analysis Dashboard")
        if st.session_state["latest_result"] is not None:
            render_analysis_dashboard(st.session_state["latest_result"], key_prefix="verify")
        else:
            st.markdown(
                """
                <div class="panel-card" style="padding:1.5rem;">
                    <h4 style="margin-top:0;">Awaiting Verification Target</h4>
                    <p style="color:#94a3b8; font-size:0.92rem;">
                        Upload an ID image and enter credential details on the left, or choose a
                        <strong>Quick Demo Mode</strong> scenario above to inspect:
                    </p>
                    <ul style="color:#cbd5e1; font-size:0.9rem; line-height:1.6;">
                        <li><strong>GENUINE</strong> — All mandatory checks pass &amp; registry matches</li>
                        <li><strong>SUSPICIOUS</strong> — Unknown ID, expired card, or incomplete fields</li>
                        <li><strong>FAKE</strong> — Confirmed field mismatch or revoked credential</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_demo_page() -> None:
    """Render dedicated Demo Mode showcase with 1-click triggers for all outcomes."""
    st.markdown("### 🧪 Demo Mode — Synthetic Test Scenarios")
    st.write(
        "Launch any prefilled synthetic credential below to demonstrate **GENUINE**, "
        "**SUSPICIOUS**, and **FAKE** classifications with an in-memory generated ID card."
    )

    presets = get_demo_presets()
    cols = st.columns(2, gap="medium")
    for idx, (name, info) in enumerate(presets.items()):
        outcome = info["expected_outcome"]
        badge_color = (
            "#10B981"
            if outcome == "GENUINE"
            else "#F59E0B"
            if outcome == "SUSPICIOUS"
            else "#EF4444"
        )
        with cols[idx % 2]:
            st.markdown(
                f"""
                <div class="panel-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <strong style="color:#f8fafc;">{html.escape(name)}</strong>
                        <span style="font-size:0.74rem; font-weight:700; color:{badge_color};
                                     border:1px solid {badge_color}; padding:0.15rem 0.5rem; border-radius:999px;">
                            {outcome}
                        </span>
                    </div>
                    <p style="color:#94a3b8; font-size:0.85rem; margin:0.45rem 0 0.65rem 0;">
                        {html.escape(info["description"])}
                    </p>
                    <div style="font-size:0.8rem; color:#cbd5e1;">
                        <code>{html.escape(info["id_number"])}</code> • {html.escape(info["full_name"])} • {html.escape(info["institution_name"])}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.button(
                f"▶ Run '{outcome}' Scenario",
                key=f"demo_btn_{idx}",
                use_container_width=True,
                on_click=apply_demo_preset,
                args=(name, True, True),
            )


def render_history_page() -> None:
    """Render session-only verification history."""
    h_col1, h_col2 = st.columns([3, 1])
    with h_col1:
        st.markdown("### 📜 Session Verification History")
        st.caption(
            "Stored strictly in temporary Streamlit session memory. Automatically wiped when the session closes."
        )
    with h_col2:
        st.button("🗑️ Clear History", on_click=clear_history, use_container_width=True)

    history = st.session_state["history"]
    if not history:
        st.info("No verifications performed in this session yet.")
        return

    for idx, item in enumerate(history):
        cls = item["classification"]
        score = item["risk_score"]
        meta = item["submitted_metadata"]
        badge = "✅" if cls == "GENUINE" else "⚠️" if cls == "SUSPICIOUS" else "🚨"
        label = (
            f"{badge} {cls} ({score}/100) — "
            f"{meta.get('id_number') or 'NO-ID'} | {meta.get('full_name') or 'Unnamed'} "
            f"[{item['timestamp_utc']}]"
        )
        with st.expander(label, expanded=(idx == 0)):
            render_analysis_dashboard(item, key_prefix=f"hist_{idx}")


def render_registry_page() -> None:
    """Display synthetic reference records from database.json."""
    st.markdown("### 🗄️ Synthetic Reference Registry (`database.json`)")
    st.caption(
        "Read-only view of the fictional reference records used by the rule-based engine."
    )
    db = load_database()
    records = db.get("records", [])
    st.info(
        f"Loaded **{len(records)}** synthetic records • Expected ID pattern: "
        f"`{db.get('metadata', {}).get('id_format_pattern', '^IDG-\\d{4}-\\d{4}$')}`"
    )
    st.dataframe(records, use_container_width=True, hide_index=True)


def render_about_page() -> None:
    """Explain architecture, rule engine logic, and zero-persistence privacy design."""
    st.markdown("### ℹ️ Verification Engine & Privacy Architecture")
    st.markdown(
        """
        <div class="panel-card">
            <h4 style="margin-top:0;">Rule-Based Verification Pipeline</h4>
            <ol style="color:#cbd5e1; line-height:1.7;">
                <li><strong>Mandatory Field Completeness:</strong> Verifies Full Name, ID Number, Institution Name, Date of Birth, and Expiry Date are populated.</li>
                <li><strong>In-Memory Image Inspection (Pillow):</strong> Validates JPG/JPEG/PNG format integrity, dimensions, and aspect ratio strictly inside RAM (<code>io.BytesIO</code>).</li>
                <li><strong>Regex Format Validation:</strong> Confirms ID Number matches <code>^IDG-\\d{4}-\\d{4}$</code>.</li>
                <li><strong>Temporal Sanity &amp; Expiry (datetime):</strong> Ensures DOB is in the past and checks whether the credential is expired.</li>
                <li><strong>Reference Registry Cross-Check (JSON):</strong> Matches ID Number against <code>database.json</code>, verifies active vs. revoked status, and detects name, institution, DOB, or expiry tampering.</li>
            </ol>
        </div>
        <div class="panel-card">
            <h4 style="margin-top:0;">Privacy &amp; Data Handling Guarantee</h4>
            <p style="color:#cbd5e1; margin-bottom:0.4rem;">
                • Uploaded images are read into temporary memory buffers and never written to local storage or external servers.<br>
                • Verification history exists only in <code>st.session_state</code> for your active browser session.<br>
                • Zero external APIs, paid services, or heavy ML dependencies are used.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.warning(DISCLAIMER_TEXT)


def render_sidebar() -> str:
    """Render sidebar navigation, live session telemetry, and privacy notice."""
    with st.sidebar:
        st.markdown("## 🛡️ IDGuard AI")
        st.caption("Fake ID Card Detector • MVP")

        page = st.radio(
            "Navigation",
            options=NAV_OPTIONS,
            key="nav_page",
        )

        st.divider()
        history = st.session_state["history"]
        g_cnt = sum(1 for r in history if r["classification"] == "GENUINE")
        s_cnt = sum(1 for r in history if r["classification"] == "SUSPICIOUS")
        f_cnt = sum(1 for r in history if r["classification"] == "FAKE")

        st.markdown("**Session Telemetry**")
        c1, c2, c3 = st.columns(3)
        c1.metric("Genuine", g_cnt)
        c2.metric("Susp.", s_cnt)
        c3.metric("Fake", f_cnt)

        if history:
            st.button("🗑️ Clear Session Data", on_click=clear_history, use_container_width=True)

        st.divider()
        st.markdown(
            """
            <div style="font-size:0.8rem; color:#94a3b8; line-height:1.45;">
                <strong>🔒 Temporary Memory Only</strong><br>
                Uploaded ID images and session logs are never stored permanently.<br><br>
                <strong>⚠️ Disclaimer</strong><br>
                This is a demonstration prototype and does not authenticate official government IDs.
            </div>
            """,
            unsafe_allow_html=True,
        )
    return page


def main() -> None:
    st.set_page_config(
        page_title="IDGuard AI – Fake ID Card Detector",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_cyber_theme()
    init_session_state()

    current_page = render_sidebar()
    render_header()

    if current_page == NAV_OPTIONS[0]:
        render_verify_page()
    elif current_page == NAV_OPTIONS[1]:
        render_demo_page()
    elif current_page == NAV_OPTIONS[2]:
        render_history_page()
    elif current_page == NAV_OPTIONS[3]:
        render_registry_page()
    else:
        render_about_page()


if __name__ == "__main__":
    main()
