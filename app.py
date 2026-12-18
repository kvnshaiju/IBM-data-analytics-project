import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import scipy.stats as sci_stats
import statsmodels.api as sm
import streamlit as st

# =============================================================================
# Page config
# =============================================================================
st.set_page_config(
    page_title="VGSales Analytics",
    page_icon="🎮",
    layout="wide",
)

# =============================================================================
# Design tokens
# =============================================================================
C_BG      = "#070B14"
C_SURFACE = "#0D1322"
C_GLASS   = "rgba(13,19,34,0.72)"
C_BORDER  = "rgba(255,255,255,0.08)"
C_CYAN    = "#00F0FF"
C_VIOLET  = "#A855F7"
C_AMBER   = "#F59E0B"
C_EMERALD = "#10B981"
C_CORAL   = "#FF4D6D"
C_TEXT    = "#F1F5F9"
C_MUTED   = "#64748B"
C_GRID    = "rgba(255,255,255,0.06)"

PALETTE = [C_CYAN, C_VIOLET, C_AMBER, C_EMERALD, C_CORAL,
           "#818CF8", "#FB923C", "#34D399", "#F472B6", "#FBBF24"]

REGION_COLORS = {"NA": C_CYAN, "EU": C_EMERALD, "JP": C_VIOLET, "Other": C_AMBER}

SALES_COLS = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]

# =============================================================================
# CSS
# =============================================================================
st.markdown("""
<style>
/* ---- Fonts ---- */
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');

html { scroll-behavior: smooth; }

/* ---- Root overrides ---- */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ---- Ambient glow background ---- */
.stApp {
    background:
        radial-gradient(circle at 15% 10%, rgba(0,240,255,0.08), transparent 40%),
        radial-gradient(circle at 85% 0%,  rgba(168,85,247,0.08), transparent 35%),
        #070B14 !important;
}

/* ---- Hide clutter, keep sidebar toggle accessible ---- */
#MainMenu        { visibility: hidden; }
footer           { visibility: hidden; }
.stDeployButton  { display: none; }
header[data-testid="stHeader"] {
    height: 0 !important;
    min-height: 0 !important;
    overflow: visible !important;
    background: transparent !important;
}
header[data-testid="stHeader"] * { visibility: visible !important; }
div[data-testid="collapsedControl"] {
    visibility: visible !important;
    display: flex !important;
}

/* ---- Main container ---- */
.block-container {
    padding-top: 0 !important;
    max-width: 1400px !important;
}

/* ---- Scroll sections ---- */
.scroll-section {
    scroll-margin-top: 24px;
    padding-top: 4px;
}

/* ---- Sidebar nav ---- */
.sidebar-nav-item,
.sidebar-nav-item:link,
.sidebar-nav-item:visited,
.sidebar-nav-item:hover,
.sidebar-nav-item:active {
    text-decoration: none !important;
}
.sidebar-nav-item {
    display: block;
    padding: 8px 14px;
    border-radius: 8px;
    border-left: 2px solid transparent;
    color: #64748B;
    font-size: 0.82rem;
    font-weight: 500;
    transition: all 0.15s;
    margin-bottom: 2px;
    cursor: pointer;
}
.sidebar-nav-item:hover {
    color: #F1F5F9;
    background: rgba(255,255,255,0.05);
    border-left-color: rgba(0,240,255,0.4);
}
.sidebar-nav-item.active {
    color: #00F0FF;
    background: rgba(0,240,255,0.08);
    border-left-color: #00F0FF;
    font-weight: 700;
    box-shadow: inset 0 0 12px rgba(0,240,255,0.06);
}
.nav-num {
    font-size: 0.95rem;
    line-height: 1;
    color: #475569;
    margin-right: 8px;
    display: inline-block;
    width: 1.3rem;
    text-align: center;
    flex-shrink: 0;
}
.sidebar-nav-item { display: flex; align-items: center; }
.sidebar-nav-item.active .nav-num { color: rgba(0,240,255,0.85); }

/* ---- Active filter pills ---- */
.filter-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 20px;
}
.filter-pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: rgba(0,240,255,0.07);
    border: 1px solid rgba(0,240,255,0.2);
    border-radius: 999px;
    padding: 3px 10px;
    font-size: 0.7rem;
    color: #94A3B8;
    font-weight: 500;
}
.filter-pill b { color: #00F0FF; }

/* ---- Section badge divider ---- */
.section-divider {
    display: flex;
    align-items: center;
    gap: 14px;
    margin: 48px 0 28px;
}
.section-badge {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #00F0FF;
    background: rgba(0,240,255,0.08);
    border: 1px solid rgba(0,240,255,0.2);
    border-radius: 999px;
    padding: 4px 14px;
    white-space: nowrap;
}
.section-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, rgba(0,240,255,0.25), transparent);
}

/* ---- Hero banner ---- */
.hero-wrap {
    background: linear-gradient(135deg, rgba(0,240,255,0.04) 0%, rgba(168,85,247,0.04) 100%);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 32px 36px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.hero-badge {
    display: inline-block;
    background: rgba(0,240,255,0.1);
    border: 1px solid rgba(0,240,255,0.25);
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #00F0FF;
    margin-bottom: 12px;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.1rem;
    font-weight: 700;
    color: #F1F5F9;
    margin: 0 0 8px 0;
    line-height: 1.15;
    letter-spacing: -0.5px;
}
.hero-sub { font-size: 0.95rem; color: #64748B; margin: 0; }
.hero-right { text-align: right; flex-shrink: 0; margin-left: 32px; }
.hero-count {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.4rem;
    font-weight: 700;
    color: #00F0FF;
    line-height: 1;
}
.hero-count-label {
    font-size: 0.75rem;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 4px;
}

/* ---- Bento card ---- */
.bento-card {
    background: rgba(13,19,34,0.72);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 20px 24px;
    transition: transform 0.2s ease, border-color 0.2s ease;
    height: 100%;
}
.bento-card:hover {
    border-color: rgba(0,240,255,0.4);
    transform: translateY(-2px);
}

/* ---- KPI bento card ---- */
.kpi-card {
    background: rgba(13,19,34,0.72);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 0;
    overflow: hidden;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.kpi-card:hover { border-color: rgba(0,240,255,0.4); transform: translateY(-2px); }
.kpi-stripe { height: 3px; width: 100%; }
.kpi-body   { padding: 16px 20px 18px; }
.kpi-label  {
    font-family: 'Inter', sans-serif;
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #64748B;
    margin-bottom: 6px;
}
.kpi-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.9rem;
    font-weight: 700;
    line-height: 1;
    margin-bottom: 4px;
}
.kpi-sub { font-size: 0.72rem; color: #64748B; font-weight: 500; }

/* ---- Sidebar — sticky ---- */
section[data-testid="stSidebar"] {
    background: #0D1322 !important;
    border-right: 1px solid rgba(255,255,255,0.06) !important;
    position: sticky !important;
    top: 0 !important;
    height: 100vh !important;
    overflow-y: auto !important;
}
/* Inner sidebar content wrapper also sticky */
div[data-testid="stSidebarContent"] {
    position: sticky;
    top: 0;
}
.sidebar-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #00F0FF;
    padding: 0.5rem 0 1rem;
}
div[data-testid="stSidebar"] .stRadio > div { display: flex; flex-wrap: wrap; gap: 6px; }
div[data-testid="stSidebar"] .stRadio label {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 0.78rem;
    color: #94A3B8;
    cursor: pointer;
    transition: all 0.15s;
}
div[data-testid="stSidebar"] .stRadio label:has(input:checked) {
    background: rgba(0,240,255,0.15);
    border-color: rgba(0,240,255,0.5);
    color: #00F0FF;
    font-weight: 600;
}
div[data-testid="stSidebar"] .stMultiSelect label,
div[data-testid="stSidebar"] .stSlider    label {
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #64748B !important;
}

/* ---- Stat test bento grid ---- */
.stat-card {
    background: rgba(13,19,34,0.72);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 20px 22px;
    height: 100%;
}
.stat-title  { font-family:'Space Grotesk',sans-serif; font-size:0.85rem; font-weight:700; color:#F1F5F9; margin-bottom:10px; }
.stat-metric { font-family:'Space Grotesk',sans-serif; font-size:1.5rem;  font-weight:700; margin-bottom:6px; }
.stat-detail { font-size:0.78rem; color:#64748B; line-height:1.5; margin-bottom:10px; }
.sig-pill {
    display: inline-block;
    background: rgba(16,185,129,0.15);
    border: 1px solid rgba(16,185,129,0.4);
    color: #10B981;
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.stat-takeaway {
    font-size: 0.78rem;
    color: #94A3B8;
    border-left: 2px solid rgba(0,240,255,0.4);
    padding-left: 10px;
    margin-top: 8px;
    line-height: 1.5;
}

/* ---- Insight accent cards ---- */
.insight-card {
    background: rgba(13,19,34,0.72);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.08);
    border-left: 3px solid #00F0FF;
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 12px;
}
.insight-num   { font-family:'Space Grotesk',sans-serif; font-size:0.65rem; font-weight:700; letter-spacing:0.14em; text-transform:uppercase; color:#00F0FF; margin-bottom:4px; }
.insight-title { font-family:'Space Grotesk',sans-serif; font-size:1rem; font-weight:700; color:#F1F5F9; margin-bottom:6px; }
.insight-ref   { font-size:0.7rem; color:#64748B; margin-bottom:8px; }
.insight-body  { font-size:0.83rem; color:#94A3B8; line-height:1.6; }

/* ---- Dataframes ---- */
div[data-testid="stDataFrame"] { border:1px solid rgba(255,255,255,0.08); border-radius:12px; overflow:hidden; }

/* ---- Dividers ---- */
hr { border-color: rgba(255,255,255,0.06) !important; }

/* ---- Expanders ---- */
div[data-testid="stExpander"] {
    background: rgba(13,19,34,0.72);
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px;
}

/* ---- Download button ---- */
div.stDownloadButton > button {
    background: rgba(0,240,255,0.12) !important;
    color: #00F0FF !important;
    border: 1px solid rgba(0,240,255,0.4) !important;
    border-radius: 999px !important;
    font-weight: 700 !important;
    padding: 8px 24px !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.04em;
    transition: all 0.15s;
}
div.stDownloadButton > button:hover { background: rgba(0,240,255,0.22) !important; }

/* ---- Right info panel ---- */
@media (min-width: 1100px) {
    .block-container {
        margin-right: 270px !important;
    }
}

#right-info-panel {
    position: fixed;
    top: 0;
    right: 0;
    width: 260px;
    height: 100vh;
    overflow-y: auto;
    padding: 24px 16px 32px;
    box-sizing: border-box;
    background: rgba(13, 19, 34, 0.78);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-left: 1px solid rgba(255, 255, 255, 0.08);
    z-index: 999;
    display: flex;
    flex-direction: column;
    gap: 16px;
}

#right-info-panel::-webkit-scrollbar { width: 4px; }
#right-info-panel::-webkit-scrollbar-track { background: transparent; }
#right-info-panel::-webkit-scrollbar-thumb { background: rgba(0,240,255,0.2); border-radius: 2px; }

@media (max-width: 1099px) {
    #right-info-panel { display: none; }
}

.rp-card {
    background: rgba(13, 19, 34, 0.60);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 16px 16px 18px;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
}

.rp-badge {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #00F0FF;
    background: rgba(0, 240, 255, 0.08);
    border: 1px solid rgba(0, 240, 255, 0.2);
    border-radius: 999px;
    padding: 3px 10px;
    display: inline-block;
    margin-bottom: 14px;
}

.rp-row {
    display: flex;
    flex-direction: column;
    gap: 1px;
    margin-bottom: 10px;
}
.rp-row:last-child { margin-bottom: 0; }

.rp-key {
    font-family: 'Inter', sans-serif;
    font-size: 0.62rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #94A3B8;
    margin-bottom: 2px;
}

.rp-val {
    font-family: 'Inter', sans-serif;
    font-size: 0.82rem;
    font-weight: 500;
    color: #F1F5F9;
    line-height: 1.4;
}

.rp-date-wrap {
    display: flex;
    align-items: center;
    gap: 6px;
}

.rp-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #00F0FF;
    box-shadow: 0 0 6px 2px rgba(0, 240, 255, 0.55);
    flex-shrink: 0;
}

.rp-link-btn {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    margin-top: 12px;
    padding: 6px 14px;
    background: rgba(0, 240, 255, 0.08);
    border: 1px solid rgba(0, 240, 255, 0.3);
    border-radius: 999px;
    color: #00F0FF !important;
    font-family: 'Inter', sans-serif;
    font-size: 0.72rem;
    font-weight: 600;
    text-decoration: none !important;
    letter-spacing: 0.03em;
    transition: background 0.15s, border-color 0.15s;
    white-space: nowrap;
}
.rp-link-btn:hover {
    background: rgba(0, 240, 255, 0.16);
    border-color: rgba(0, 240, 255, 0.55);
}

/* ---- AI Chatbot card ---- */
.rp-chat-card {
    background: rgba(13, 19, 34, 0.60);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 14px 14px 16px;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    display: flex;
    flex-direction: column;
    gap: 8px;
}
.rp-chat-messages {
    max-height: 260px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding-right: 2px;
}
.rp-chat-messages::-webkit-scrollbar { width: 3px; }
.rp-chat-messages::-webkit-scrollbar-track { background: transparent; }
.rp-chat-messages::-webkit-scrollbar-thumb { background: rgba(0,240,255,0.2); border-radius:2px; }
.rp-msg {
    font-family: 'Inter', sans-serif;
    font-size: 0.75rem;
    line-height: 1.5;
    padding: 7px 10px;
    border-radius: 10px;
    max-width: 92%;
    word-break: break-word;
}
.rp-msg-user {
    background: rgba(0,240,255,0.10);
    border: 1px solid rgba(0,240,255,0.18);
    color: #E2E8F0;
    align-self: flex-end;
    border-bottom-right-radius: 3px;
}
.rp-msg-ai {
    background: rgba(168,85,247,0.10);
    border: 1px solid rgba(168,85,247,0.18);
    color: #E2E8F0;
    align-self: flex-start;
    border-bottom-left-radius: 3px;
}
.rp-msg-system {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    color: #64748B;
    font-size: 0.7rem;
    align-self: center;
    text-align: center;
    max-width: 100%;
}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# Right Info Panel (static HTML shell — chat widget injected below via st.*)
# =============================================================================
st.markdown("""
<div id="right-info-panel">

  <!-- AI Assistant placeholder — filled by Streamlit components below -->
  <div id="rp-ai-slot"></div>

  <!-- Card 1: Student Profile -->
  <div class="rp-card">
    <div class="rp-badge">Student Profile</div>
    <div class="rp-row">
      <div class="rp-key">Name</div>
      <div class="rp-val">Kevin S</div>
    </div>
    <div class="rp-row">
      <div class="rp-key">Reg. No</div>
      <div class="rp-val">26250149</div>
    </div>
    <div class="rp-row">
      <div class="rp-key">Branch</div>
      <div class="rp-val">MCA</div>
    </div>
    <div class="rp-row">
      <div class="rp-key">Year</div>
      <div class="rp-val">1st Year</div>
    </div>
    <div class="rp-row">
      <div class="rp-key">College</div>
      <div class="rp-val">St. Aloysius (Deemed to be University), Mangaluru</div>
    </div>
    <div class="rp-row">
      <div class="rp-key">Date</div>
      <div class="rp-val">
        <div class="rp-date-wrap">
          <div class="rp-dot"></div>
          <span>18-12-2026</span>
        </div>
      </div>
    </div>
  </div>

  <!-- Card 2: Project Details -->
  <div class="rp-card">
    <div class="rp-badge">Project Details</div>
    <div class="rp-row">
      <div class="rp-key">Title</div>
      <div class="rp-val">Video Game Sales Data Analysis</div>
    </div>
    <div class="rp-row">
      <div class="rp-key">Description</div>
      <div class="rp-val" style="font-size:0.76rem;color:#94A3B8;line-height:1.55;">
        An end-to-end exploratory and statistical analysis of 16,323 video game releases
        (1980&ndash;2016) comparing regional tastes (NA, EU, JP, Other), platform dominance,
        genre trends over time, and correlation/regression modeling.
      </div>
    </div>
    <div class="rp-row" style="margin-top:8px;">
      <div class="rp-key">Data Source</div>
      <div class="rp-val">Kaggle (vgchartz.com scrape)</div>
    </div>
    <a class="rp-link-btn"
       href="https://www.kaggle.com/datasets/gregorut/videogamesales"
       target="_blank"
       rel="noopener noreferrer">
      Open Kaggle Dataset &#8599;
    </a>
  </div>

</div>
""", unsafe_allow_html=True)

# =============================================================================
# AI Assistant Widget (injected into #rp-ai-slot in the right panel)
# =============================================================================
import streamlit.components.v1 as _cv1
_cv1.html("""
<script>
(function() {
  /* Wait for the slot to exist in the parent frame, then build the widget */
  function inject() {
    var pdoc;
    try { pdoc = window.parent.document; } catch(e) { return; }
    var slot = pdoc.getElementById('rp-ai-slot');
    if (!slot) { setTimeout(inject, 300); return; }
    if (slot.dataset.aiLoaded) return;
    slot.dataset.aiLoaded = '1';

    var SYSTEM_PROMPT = `You are an expert data analyst assistant for the Video Game Sales Analysis project.

Dataset summary:
- 16,323 cleaned video game releases (1980-2016) from VGChartz via Kaggle
- Columns: Rank, Name, Platform (31 unique), Year, Genre (12 unique), Publisher (578 unique), NA_Sales, EU_Sales, JP_Sales, Other_Sales, Global_Sales (all in millions of units)
- Raw: 16,598 rows → dropped 275 rows (271 null Year + 4 post-2016) → 16,323 clean rows, zero missing values
- Wide format: 16,323 × 11 | Long format (melted): 65,292 × 9

Key findings:
- PS2 is #1 platform with ~1,233M global sales
- Action genre leads with ~1,723M (21% of total); Sports is #2
- NA Sales correlates 0.941 with Global Sales; JP only 0.613
- Pearson JP-NA = +0.451 (mega-hit inflation); Spearman JP-NA = -0.226 (true rank divergence — Japan prefers RPGs, NA prefers Action)
- Chi-square test: Genre distribution JP vs NA is significantly different (p < 0.001, Cramér's V = 0.25)
- Kruskal-Wallis: Sales differ significantly across top 5 platforms (p < 0.001)
- Linear regression Global ~ NA + EU: R² = 0.965 (NA coeff ≈ 1.15, EU coeff ≈ 1.37)
- Bootstrap 95% CI for median global sales: ~[0.17M, 0.17M] — very stable
- Industry peaked ~2008–2009 (Wii/DS era), declined through 2016
- Nintendo is top publisher; top 15 publishers dominate the market

Answer questions about the data, methodology, statistical results, charts, and analytical insights. Be concise and factual.`;

    var history = []; // {role, content}

    /* ── Build HTML ── */
    slot.innerHTML = \x60
<div class="rp-card rp-chat-card" id="ai-chat-box">
  <div class="rp-badge" style="display:flex;align-items:center;gap:6px;">
    <span style="font-size:0.85rem;">&#129302;</span> AI Assistant
    <span id="ai-status-dot" style="margin-left:auto;width:7px;height:7px;border-radius:50%;
          background:#64748B;flex-shrink:0;"></span>
  </div>

  <!-- API key row -->
  <div id="ai-key-row" style="display:flex;flex-direction:column;gap:4px;">
    <div class="rp-key">Groq API Key</div>
    <div style="display:flex;gap:5px;">
      <input id="ai-key-input" type="password" placeholder="gsk_..." autocomplete="off"
        style="flex:1;background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
               border-radius:8px;padding:5px 8px;font-size:0.72rem;color:#F1F5F9;
               font-family:'Inter',sans-serif;outline:none;min-width:0;" />
      <button id="ai-key-btn"
        style="background:rgba(0,240,255,0.1);border:1px solid rgba(0,240,255,0.3);
               border-radius:8px;padding:5px 10px;color:#00F0FF;font-size:0.7rem;
               font-weight:600;cursor:pointer;white-space:nowrap;font-family:'Inter',sans-serif;">
        Connect
      </button>
    </div>
    <div id="ai-key-hint" class="rp-key" style="color:#475569;font-size:0.6rem;text-transform:none;
         letter-spacing:0;margin-top:1px;">
      Get a free key at console.groq.com
    </div>
  </div>

  <!-- Messages -->
  <div class="rp-chat-messages" id="ai-msgs">
    <div class="rp-msg rp-msg-system">Enter your Groq API key to start chatting about the dataset.</div>
  </div>

  <!-- Input row (hidden until key set) -->
  <div id="ai-input-row" style="display:none;gap:5px;align-items:flex-end;">
    <textarea id="ai-user-input" rows="2" placeholder="Ask about the data…"
      style="flex:1;background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);
             border-radius:8px;padding:6px 8px;font-size:0.72rem;color:#F1F5F9;resize:none;
             font-family:'Inter',sans-serif;outline:none;width:100%;box-sizing:border-box;
             line-height:1.4;"></textarea>
    <button id="ai-send-btn"
      style="background:rgba(0,240,255,0.12);border:1px solid rgba(0,240,255,0.35);
             border-radius:8px;padding:6px 11px;color:#00F0FF;font-size:0.75rem;
             font-weight:700;cursor:pointer;font-family:'Inter',sans-serif;white-space:nowrap;
             flex-shrink:0;">
      &#10148;
    </button>
  </div>

  <!-- Clear button -->
  <div id="ai-clear-row" style="display:none;text-align:right;">
    <button id="ai-clear-btn"
      style="background:none;border:none;color:#475569;font-size:0.65rem;cursor:pointer;
             font-family:'Inter',sans-serif;padding:0;">
      Clear chat
    </button>
  </div>
</div>\x60;

    /* ── Grab elements ── */
    var keyInput   = pdoc.getElementById('ai-key-input');
    var keyBtn     = pdoc.getElementById('ai-key-btn');
    var keyHint    = pdoc.getElementById('ai-key-hint');
    var keyRow     = pdoc.getElementById('ai-key-row');
    var inputRow   = pdoc.getElementById('ai-input-row');
    var clearRow   = pdoc.getElementById('ai-clear-row');
    var userInput  = pdoc.getElementById('ai-user-input');
    var sendBtn    = pdoc.getElementById('ai-send-btn');
    var clearBtn   = pdoc.getElementById('ai-clear-btn');
    var msgs       = pdoc.getElementById('ai-msgs');
    var statusDot  = pdoc.getElementById('ai-status-dot');
    var apiKey     = '';
    var busy       = false;

    function setStatus(state) {
      if (state === 'online')  { statusDot.style.background = '#10B981'; statusDot.style.boxShadow = '0 0 5px rgba(16,185,129,0.6)'; }
      if (state === 'busy')    { statusDot.style.background = '#F59E0B'; statusDot.style.boxShadow = '0 0 5px rgba(245,158,11,0.6)'; }
      if (state === 'offline') { statusDot.style.background = '#64748B'; statusDot.style.boxShadow = 'none'; }
    }

    function addMsg(role, text) {
      var div = pdoc.createElement('div');
      div.className = 'rp-msg ' + (role === 'user' ? 'rp-msg-user' : role === 'ai' ? 'rp-msg-ai' : 'rp-msg-system');
      div.textContent = text;
      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
      return div;
    }

    function addTyping() {
      var div = pdoc.createElement('div');
      div.className = 'rp-msg rp-msg-ai';
      div.id = 'ai-typing';
      div.innerHTML = '<span style="opacity:0.6;font-size:0.85rem;">&#8226;&#8226;&#8226;</span>';
      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
    }

    function removeTyping() {
      var t = pdoc.getElementById('ai-typing');
      if (t) t.remove();
    }

    /* ── Connect button ── */
    keyBtn.addEventListener('click', function() {
      var k = keyInput.value.trim();
      if (!k.startsWith('gsk_') || k.length < 20) {
        keyHint.style.color = '#FF4D6D';
        keyHint.textContent = 'Invalid key — should start with gsk_';
        return;
      }
      apiKey = k;
      keyRow.style.display = 'none';
      inputRow.style.display = 'flex';
      clearRow.style.display = 'block';
      setStatus('online');
      msgs.innerHTML = '';
      addMsg('system', '🤖 Connected! Ask me anything about the Video Game Sales dataset.');
    });

    keyInput.addEventListener('keydown', function(e) {
      if (e.key === 'Enter') keyBtn.click();
    });

    /* ── Send message ── */
    async function sendMessage() {
      if (busy || !apiKey) return;
      var text = userInput.value.trim();
      if (!text) return;
      userInput.value = '';
      busy = true;
      setStatus('busy');
      sendBtn.disabled = true;

      addMsg('user', text);
      history.push({ role: 'user', content: text });
      addTyping();

      var messages = [
        { role: 'system', content: SYSTEM_PROMPT }
      ].concat(history.slice(-10)); // keep last 10 turns for context

      try {
        var resp = await fetch('https://api.groq.com/openai/v1/chat/completions', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': 'Bearer ' + apiKey
          },
          body: JSON.stringify({
            model: 'llama-3.3-70b-versatile',
            messages: messages,
            max_tokens: 512,
            temperature: 0.4
          })
        });

        removeTyping();

        if (!resp.ok) {
          var err = await resp.json().catch(function(){ return {}; });
          var msg = (err.error && err.error.message) ? err.error.message : 'API error ' + resp.status;
          addMsg('system', '⚠ ' + msg);
          history.pop(); // remove failed user turn
        } else {
          var data = await resp.json();
          var reply = data.choices[0].message.content.trim();
          addMsg('ai', reply);
          history.push({ role: 'assistant', content: reply });
        }
      } catch(e) {
        removeTyping();
        addMsg('system', '⚠ Network error — check your connection.');
        history.pop();
      }

      busy = false;
      setStatus('online');
      sendBtn.disabled = false;
    }

    sendBtn.addEventListener('click', sendMessage);
    userInput.addEventListener('keydown', function(e) {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); }
    });

    clearBtn.addEventListener('click', function() {
      history = [];
      msgs.innerHTML = '';
      addMsg('system', '🤖 Chat cleared. Ask me anything!');
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function() { setTimeout(inject, 600); });
  } else {
    setTimeout(inject, 600);
  }
})();
</script>
""", height=0)

# =============================================================================
# Data loading
# =============================================================================
@st.cache_data
def load_data():
    wide         = pd.read_parquet("data/clean.parquet")
    long         = pd.read_csv("data/clean_long.csv", keep_default_na=False, na_values=[""])
    cleaning_log = pd.read_csv("outputs/cleaning_log.csv")
    dist_summary = pd.read_csv("outputs/distribution_summary.csv")
    return wide, long, cleaning_log, dist_summary

wide, long, cleaning_log, dist_summary = load_data()

# =============================================================================
# Sidebar — filters only
# =============================================================================
# --- Filters in popover (sidebar area cleared for nav) ---
all_genres    = sorted(wide["Genre"].unique().tolist())
all_platforms = sorted(wide["Platform"].unique().tolist())

# Popover state lives in session_state so filters persist on rerun
if "year_range"    not in st.session_state: st.session_state.year_range    = (1980, 2016)
if "region_choice" not in st.session_state: st.session_state.region_choice = "All"
if "sel_genres"    not in st.session_state: st.session_state.sel_genres    = all_genres
if "sel_platforms" not in st.session_state: st.session_state.sel_platforms = all_platforms

# Sidebar — navigation + filter button at bottom
st.sidebar.markdown('<div class="sidebar-title">Navigation</div>', unsafe_allow_html=True)
st.sidebar.markdown("""
<div id="sidebar-nav">
  <a class="sidebar-nav-item" data-target="data-table" onclick="scrollTo('data-table')">
    <span class="nav-num">&#128202;</span>Data Table
  </a>
  <a class="sidebar-nav-item" data-target="profile" onclick="scrollTo('profile')">
    <span class="nav-num">&#128270;</span>Profile
  </a>
  <a class="sidebar-nav-item" data-target="cleaning" onclick="scrollTo('cleaning')">
    <span class="nav-num">&#10024;</span>Cleaning
  </a>
  <a class="sidebar-nav-item" data-target="manipulation" onclick="scrollTo('manipulation')">
    <span class="nav-num">&#128257;</span>Manipulation
  </a>
  <a class="sidebar-nav-item" data-target="distribution" onclick="scrollTo('distribution')">
    <span class="nav-num">&#128200;</span>Distribution
  </a>
  <a class="sidebar-nav-item" data-target="statistics" onclick="scrollTo('statistics')">
    <span class="nav-num">&#129520;</span>Statistics
  </a>
  <a class="sidebar-nav-item" data-target="correlation" onclick="scrollTo('correlation')">
    <span class="nav-num">&#128506;</span>Correlation
  </a>
  <a class="sidebar-nav-item" data-target="visualisation" onclick="scrollTo('visualisation')">
    <span class="nav-num">&#127775;</span>Visualisation
  </a>
  <a class="sidebar-nav-item" data-target="insights" onclick="scrollTo('insights')">
    <span class="nav-num">&#128161;</span>Insights
  </a>
</div>
""", unsafe_allow_html=True)

# Filter divider in sidebar
st.sidebar.markdown(
    "<div style='margin:20px 0 10px;border-top:1px solid rgba(255,255,255,0.06);'></div>",
    unsafe_allow_html=True,
)

# Filters popover — lives inside the sidebar nav
with st.sidebar.popover("🎛 Filters", use_container_width=True):
    st.markdown("#### Global Filters")
    new_year = st.slider(
        "Year range",
        min_value=int(wide["Year"].min()),
        max_value=int(wide["Year"].max()),
        value=st.session_state.year_range,
        key="_pop_year",
    )
    new_region = st.radio(
        "Region focus",
        ["All", "NA", "EU", "JP", "Other"],
        index=["All","NA","EU","JP","Other"].index(st.session_state.region_choice),
        horizontal=True,
        key="_pop_region",
    )
    new_genres = st.multiselect(
        "Genre",
        all_genres,
        default=st.session_state.sel_genres,
        key="_pop_genres",
    )
    new_platforms = st.multiselect(
        "Platform",
        all_platforms,
        default=st.session_state.sel_platforms,
        key="_pop_platforms",
    )
    if st.button("Apply Filters", type="primary"):
        st.session_state.year_range    = new_year
        st.session_state.region_choice = new_region
        st.session_state.sel_genres    = new_genres if new_genres else all_genres
        st.session_state.sel_platforms = new_platforms if new_platforms else all_platforms
        st.rerun()

# Read filter values from session_state
year_range    = st.session_state.year_range
region_choice = st.session_state.region_choice
sel_genres    = st.session_state.sel_genres    if st.session_state.sel_genres    else all_genres
sel_platforms = st.session_state.sel_platforms if st.session_state.sel_platforms else all_platforms

mask = (
    wide["Year"].between(year_range[0], year_range[1])
    & wide["Genre"].isin(sel_genres)
    & wide["Platform"].isin(sel_platforms)
)
df = wide[mask].copy()

region_col_map = {"NA":"NA_Sales","EU":"EU_Sales","JP":"JP_Sales","Other":"Other_Sales"}
sales_col = region_col_map.get(region_choice, "Global_Sales")

long_mask = (
    long["Year"].between(year_range[0], year_range[1])
    & long["Genre"].isin(sel_genres)
    & long["Platform"].isin(sel_platforms)
)
df_long_all = long[long_mask].copy()
df_long = (df_long_all[df_long_all["Region"] == region_choice]
           if region_choice != "All" else df_long_all)

# =============================================================================
# Helpers
# =============================================================================
def safe_top(series):
    return series.idxmax() if not series.empty else "N/A"

def style_fig(fig, title="", height=420):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=C_TEXT, size=12),
        title=dict(text=f"<b>{title}</b>" if title else fig.layout.title.text or "",
                   font=dict(family="Space Grotesk, sans-serif", size=14, color=C_TEXT),
                   x=0, xanchor="left", pad=dict(l=4)),
        colorway=PALETTE,
        margin=dict(t=52, b=36, l=12, r=12),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)", font=dict(size=11)),
        hoverlabel=dict(bgcolor="#0F172A", bordercolor="rgba(0,240,255,0.3)",
                        font=dict(family="Inter", color=C_TEXT)),
        height=height,
    )
    fig.update_xaxes(gridcolor=C_GRID, gridwidth=1, griddash="dot",
                     zeroline=True, zerolinecolor="rgba(255,255,255,0.1)", zerolinewidth=1,
                     linecolor="rgba(255,255,255,0.08)")
    fig.update_yaxes(gridcolor=C_GRID, gridwidth=1, griddash="dot",
                     zeroline=True, zerolinecolor="rgba(255,255,255,0.1)", zerolinewidth=1,
                     linecolor="rgba(255,255,255,0.08)")
    return fig

def kpi_card(label, value, sub="", color=C_CYAN):
    st.markdown(f"""
<div class="kpi-card">
  <div class="kpi-stripe" style="background:{color};"></div>
  <div class="kpi-body">
    <div class="kpi-label">{label}</div>
    <div class="kpi-value" style="color:{color};">{value}</div>
    <div class="kpi-sub">{sub}</div>
  </div>
</div>""", unsafe_allow_html=True)

def kpi_row_html(total_sales, total_games, top_genre, top_platform):
    c1, c2, c3, c4 = st.columns(4)
    with c1: kpi_card("Total Sales (M)", f"{total_sales:,.1f}", "Global units sold", C_CYAN)
    with c2: kpi_card("Total Titles",    f"{total_games:,}",   "Unique games",       C_VIOLET)
    with c3: kpi_card("Top Genre",        top_genre,           "By total sales",      C_AMBER)
    with c4: kpi_card("Top Platform",     top_platform,        "By total sales",      C_EMERALD)

def section_divider(num, label):
    st.markdown(f"""
<div class="section-divider">
  <div class="section-badge">{num} &middot; {label}</div>
  <div class="section-line"></div>
</div>""", unsafe_allow_html=True)

import streamlit.components.v1 as components

# Active-filter pills shown at top of main content
genre_summary = f"{len(sel_genres)} genres" if len(sel_genres) < len(all_genres) else "All genres"
plat_summary  = f"{len(sel_platforms)} platforms" if len(sel_platforms) < len(all_platforms) else "All platforms"
st.markdown(f"""
<div class="filter-bar">
  <div class="filter-pill"><b>Years:</b> {year_range[0]}&ndash;{year_range[1]}</div>
  <div class="filter-pill"><b>Region:</b> {region_choice}</div>
  <div class="filter-pill"><b>Genre:</b> {genre_summary}</div>
  <div class="filter-pill"><b>Platform:</b> {plat_summary}</div>
</div>""", unsafe_allow_html=True)

# =============================================================================
# Hero + Project Intro
# =============================================================================
st.markdown(f"""
<div class="hero-wrap">
  <div>
    <div class="hero-badge">P27 &bull; Video Game Sales Analytics</div>
    <div class="hero-title">Which Platforms &amp; Genres Win?</div>
    <div class="hero-sub">16,323 cleaned titles &bull; 1980&ndash;2016 &bull; VGChartz &bull;
    Sales in millions of units &bull; Click <b>🎛 Filters</b> to refine all sections.</div>
  </div>
  <div class="hero-right">
    <div class="hero-count">{len(wide):,}</div>
    <div class="hero-count-label">Clean Titles</div>
  </div>
</div>

<!-- ── Project Title ── -->
<div style="margin-top:28px;margin-bottom:6px;">
  <div style="font-family:'Space Grotesk',sans-serif;font-size:0.6rem;font-weight:700;
              letter-spacing:0.18em;text-transform:uppercase;color:#00F0FF;
              background:rgba(0,240,255,0.08);border:1px solid rgba(0,240,255,0.2);
              border-radius:999px;padding:3px 12px;display:inline-block;margin-bottom:12px;">
    Project Title
  </div>
  <div style="font-family:'Space Grotesk',sans-serif;font-size:1.65rem;font-weight:700;
              color:#F1F5F9;line-height:1.2;letter-spacing:-0.3px;">
    Video Game Sales Data Analysis
  </div>
</div>

<!-- ── Three-column intro cards ── -->
<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:20px;margin-bottom:4px;">

  <!-- Problem Statement -->
  <div style="background:rgba(13,19,34,0.72);backdrop-filter:blur(12px);
              border:1px solid rgba(255,255,255,0.08);border-top:3px solid #00F0FF;
              border-radius:16px;padding:20px 22px;">
    <div style="font-family:'Space Grotesk',sans-serif;font-size:0.6rem;font-weight:700;
                letter-spacing:0.16em;text-transform:uppercase;color:#00F0FF;margin-bottom:10px;">
      Problem Statement
    </div>
    <div style="font-size:0.85rem;color:#F1F5F9;font-weight:600;line-height:1.45;margin-bottom:8px;">
      What drives video game sales across global regions, and can we identify which platforms,
      genres, and publishers consistently outperform?
    </div>
    <div style="font-size:0.8rem;color:#94A3B8;line-height:1.6;">
      Regional tastes diverge sharply — a title that dominates North America may underperform
      in Japan. This analysis quantifies those divergences, tests them statistically, and
      produces a regression model to predict global sales from regional performance.
    </div>
  </div>

  <!-- About the Data -->
  <div style="background:rgba(13,19,34,0.72);backdrop-filter:blur(12px);
              border:1px solid rgba(255,255,255,0.08);border-top:3px solid #A855F7;
              border-radius:16px;padding:20px 22px;">
    <div style="font-family:'Space Grotesk',sans-serif;font-size:0.6rem;font-weight:700;
                letter-spacing:0.16em;text-transform:uppercase;color:#A855F7;margin-bottom:10px;">
      About the Data
    </div>
    <div style="font-size:0.85rem;color:#F1F5F9;font-weight:600;line-height:1.45;margin-bottom:8px;">
      VGChartz Web Scrape &mdash; Kaggle Dataset by Gregory Smith
    </div>
    <div style="font-size:0.8rem;color:#94A3B8;line-height:1.6;">
      <b style="color:#F1F5F9;">16,598 raw rows</b> scraped from vgchartz.com, cleaned to
      <b style="color:#00F0FF;">16,323 titles</b> across <b style="color:#F1F5F9;">31 platforms</b>
      and <b style="color:#F1F5F9;">12 genres</b> (1980&ndash;2016). Sales figures are in
      <b style="color:#F1F5F9;">millions of units</b> shipped, split across four regions:
      NA, EU, JP, and Other.
    </div>
  </div>

  <!-- Objectives -->
  <div style="background:rgba(13,19,34,0.72);backdrop-filter:blur(12px);
              border:1px solid rgba(255,255,255,0.08);border-top:3px solid #F59E0B;
              border-radius:16px;padding:20px 22px;">
    <div style="font-family:'Space Grotesk',sans-serif;font-size:0.6rem;font-weight:700;
                letter-spacing:0.16em;text-transform:uppercase;color:#F59E0B;margin-bottom:10px;">
      Objectives
    </div>
    <ul style="font-size:0.8rem;color:#94A3B8;line-height:1.75;padding-left:1.1rem;margin:0;">
      <li>Profile &amp; clean raw data to zero missing values</li>
      <li>Reshape wide&rarr;long for regional comparison</li>
      <li>Analyse distributions, skewness &amp; outliers</li>
      <li>Run Chi-square, Kruskal-Wallis, regression &amp; bootstrap tests</li>
      <li>Map regional correlation divergence (JP &harr; NA flip)</li>
      <li>Visualise platform, genre &amp; publisher trends (1980&ndash;2016)</li>
    </ul>
  </div>

</div>
""", unsafe_allow_html=True)

# =============================================================================
# Scroll-spy + smooth click script (accesses window.parent for Streamlit iframe)
# =============================================================================
components.html("""
<script>
/*
  Scroll-spy for Streamlit.
  KEY INSIGHT: this script runs inside a height=0 child iframe.
  getBoundingClientRect() here is relative to the child iframe viewport,
  NOT the parent page — so it's useless for measuring section positions.

  Solution: inject a self-contained spy function directly onto window.parent
  so ALL coordinate math runs in the parent frame's context where
  getBoundingClientRect() returns real page-relative values.
*/
(function() {
  var SECTIONS = ["data-table","profile","cleaning","manipulation","distribution","statistics","correlation","visualisation","insights"];

  try {
    // ── Everything below executes in PARENT frame context ──────────────
    var p = window.parent;
    var doc = p.document;

    // Guard: only install once per page lifetime
    if (p.__vgSpyInstalled) return;
    p.__vgSpyInstalled = true;

    var _clicking = false;
    var _intervalId = null;

    // ── activateNav: add .active to matching sidebar link ──────────────
    function activateNav(id) {
      doc.querySelectorAll('.sidebar-nav-item').forEach(function(el) {
        el.classList.remove('active');
      });
      var target = doc.querySelector('.sidebar-nav-item[data-target="' + id + '"]');
      if (target) target.classList.add('active');
    }

    // ── scrollToSection: smooth-scroll + temporarily lock spy ──────────
    function scrollToSection(id) {
      var el = doc.getElementById(id);
      if (!el) return;
      _clicking = true;
      activateNav(id);
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      p.setTimeout(function() { _clicking = false; }, 1200);
    }

    // Expose for sidebar onclick attributes
    p.scrollTo = scrollToSection;

    // ── Core spy: scan ALL section anchors using parent-frame rects ─────
    function scanSections() {
      if (_clicking) return;
      var THRESHOLD = 160; // px from top of parent viewport
      var current = SECTIONS[0];
      for (var i = 0; i < SECTIONS.length; i++) {
        var el = doc.getElementById(SECTIONS[i]);
        if (!el) continue;
        // rect.top is relative to parent viewport — correct!
        var top = el.getBoundingClientRect().top;
        if (top <= THRESHOLD) {
          current = SECTIONS[i];
        }
      }
      activateNav(current);
    }

    // ── Wire sidebar nav clicks ─────────────────────────────────────────
    function wireClicks() {
      doc.querySelectorAll('.sidebar-nav-item').forEach(function(el) {
        var fresh = el.cloneNode(true);
        el.parentNode.replaceChild(fresh, el);
        fresh.addEventListener('click', function(e) {
          e.preventDefault();
          scrollToSection(fresh.getAttribute('data-target'));
        });
      });
    }

    // ── Poll every 150 ms — works regardless of which element scrolls ──
    // This is the only reliable technique when the scroll container
    // is unknown and cross-iframe event propagation is blocked.
    function startPolling() {
      if (_intervalId) p.clearInterval(_intervalId);
      _intervalId = p.setInterval(scanSections, 150);
    }

    // ── Init: wait until sidebar nav and first section exist ───────────
    function init() {
      var nav = doc.querySelector('#sidebar-nav');
      var firstSec = doc.getElementById(SECTIONS[0]);
      if (!nav || !firstSec) {
        p.setTimeout(init, 300);
        return;
      }
      wireClicks();
      scanSections();   // set correct highlight immediately
      startPolling();   // keep it updating while user scrolls
    }

    p.setTimeout(init, 600);

  } catch(e) {
    // cross-origin block — silently ignore
  }
})();
</script>
""", height=0)

# =============================================================================
# SECTION 01 — Data Table
# =============================================================================
st.markdown('<div id="data-table" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("01", "DATA TABLE")

col_ref = sales_col if region_choice != "All" else "Global_Sales"
kpi_row_html(df[col_ref].sum(), df["Name"].nunique(),
             safe_top(df.groupby("Genre")[col_ref].sum()),
             safe_top(df.groupby("Platform")[col_ref].sum()))

st.markdown(f"""
<div class="bento-card" style="margin-top:20px;">
  <div style="font-family:'Space Grotesk',sans-serif;font-size:1.1rem;font-weight:700;
              color:{C_TEXT};margin-bottom:8px;">Dataset Granularity</div>
  <div style="font-size:0.88rem;color:#94A3B8;line-height:1.75;">
    <b style="color:{C_TEXT};">One row = one video game release on a specific platform.</b>
    The same title (e.g. FIFA 14) appears as separate rows for PS3, X360, Wii, etc.
    Sales are in <b style="color:{C_TEXT};">millions of units</b> shipped.<br><br>
    Sourced from <b style="color:{C_TEXT};">VGChartz</b> &mdash;
    <b style="color:{C_CYAN};">16,323 titles</b> across 31 platforms (1980&ndash;2016).
  </div>
</div>
""", unsafe_allow_html=True)

col_s, col_n = st.columns([3, 1])
with col_s:
    search = st.text_input("Search by name or publisher", placeholder="e.g. Mario, Nintendo")
with col_n:
    top_n = st.slider("Show top N", 10, 500, 100, step=10)

display = df.copy()
if search:
    q = search.lower()
    display = display[
        display["Name"].str.lower().str.contains(q, na=False) |
        display["Publisher"].str.lower().str.contains(q, na=False)
    ]
table = (display.sort_values("Global_Sales", ascending=False).head(top_n)
         [["Rank","Name","Platform","Year","Genre","Publisher",
           "NA_Sales","EU_Sales","JP_Sales","Other_Sales","Global_Sales"]]
         .reset_index(drop=True))
st.dataframe(table, use_container_width=True, height=320)
st.caption(f"Showing top {min(top_n, len(display)):,} of {len(display):,} matching games "
           f"&bull; sorted by Global Sales &bull; scroll inside the table to explore.")

# =============================================================================
# SECTION 02 — Profile
# =============================================================================
st.markdown('<div id="profile" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("02", "PROFILE")

c1, c2, c3 = st.columns(3)
with c1: kpi_card("Total Rows (clean)", f"{len(wide):,}",    "After all cleaning steps", C_CYAN)
with c2: kpi_card("Total Columns",      str(wide.shape[1]),  "11 feature columns",        C_VIOLET)
with c3: kpi_card("Missing Values",     "0",                 "All columns complete",       C_EMERALD)

st.divider()
st.subheader("Column Profile")
profile_df = pd.DataFrame({
    "Column":  wide.columns.tolist(),
    "Dtype":   [str(d) for d in wide.dtypes],
    "Non-Null": wide.notnull().sum().values,
    "Null":     wide.isnull().sum().values,
    "Unique":   wide.nunique().values,
    "Example":  [str(wide[c].dropna().iloc[0]) if wide[c].dropna().shape[0] > 0 else "" for c in wide.columns],
})
st.dataframe(profile_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Summary Statistics (describe)")
st.dataframe(wide.describe().round(3), use_container_width=True)

st.divider()
st.subheader("Categorical Summary")
cat_cols = wide.select_dtypes(include="object").columns.tolist()
cat_summary = pd.DataFrame({
    "Column":       cat_cols,
    "Unique Count": [wide[c].nunique() for c in cat_cols],
    "Top Value":    [wide[c].value_counts().index[0] for c in cat_cols],
    "Top Freq":     [int(wide[c].value_counts().iloc[0]) for c in cat_cols],
    "Top %":        [f"{wide[c].value_counts().iloc[0]/len(wide)*100:.1f}%" for c in cat_cols],
})
st.dataframe(cat_summary, use_container_width=True, hide_index=True)

# =============================================================================
# SECTION 03 — Cleaning
# =============================================================================
st.markdown('<div id="cleaning" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("03", "CLEANING")

cl1, cl2, cl3 = st.columns(3)
with cl1: kpi_card("Raw Rows",     "16,598", "Before any cleaning",       C_AMBER)
with cl2: kpi_card("Rows Dropped", "275",    "Null Year + post-2016",      C_CORAL)
with cl3: kpi_card("Clean Rows",   "16,323", "Zero missing values remain", C_EMERALD)

st.divider()
st.subheader("Cleaning Log")
st.caption("Step-by-step record of every transformation applied to raw.csv → clean.parquet.")
st.dataframe(cleaning_log, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Year Distribution — 2016 Cutoff")
st.caption("4 post-2016 rows were sparse and dropped. The chart below shows the final clean distribution.")
year_dist = wide["Year"].value_counts().sort_index().reset_index()
year_dist.columns = ["Year", "Count"]
fig_yr = px.bar(year_dist, x="Year", y="Count",
                labels={"Count": "Number of titles"},
                color_discrete_sequence=[C_CYAN])
fig_yr.update_traces(marker_line_width=0)
fig_yr.update_layout(bargap=0.08)
style_fig(fig_yr, title="Games Released per Year — Raw 16,598 → Clean 16,323 (1980–2016)", height=380)
st.plotly_chart(fig_yr, use_container_width=True)

# =============================================================================
# SECTION 04 — Manipulation
# =============================================================================
st.markdown('<div id="manipulation" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("04", "MANIPULATION")

st.markdown(f"""
<div class="bento-card">
  <div style="font-family:'Space Grotesk',sans-serif;font-size:1.05rem;font-weight:700;
              color:{C_TEXT};margin-bottom:10px;">Wide → Long Reshape</div>
  <div style="font-size:0.87rem;color:#94A3B8;line-height:1.75;">
    The original wide format has one row per game with four region sales columns
    (<code style="color:{C_CYAN};">NA_Sales</code>, <code style="color:{C_CYAN};">EU_Sales</code>,
    <code style="color:{C_CYAN};">JP_Sales</code>, <code style="color:{C_CYAN};">Other_Sales</code>).
    <br><br>
    Using <b style="color:{C_TEXT};">pd.melt()</b>, each game is unpivoted into 4 rows — one per region —
    yielding <b style="color:{C_CYAN};">65,292 rows × 9 columns</b> in <code>data/clean_long.csv</code>.
    This long format enables faceted group-by operations across regions.
  </div>
</div>
""", unsafe_allow_html=True)

man1, man2 = st.columns(2)
with man1:
    kpi_card("Wide Rows",  f"{len(wide):,}",   "16,323 games × 11 cols",  C_CYAN)
with man2:
    kpi_card("Long Rows",  f"{len(long):,}",   "65,292 rows × 9 cols",    C_VIOLET)

st.divider()
st.subheader("Long-Format Preview (first 10 rows)")
long_preview_cols = [c for c in ["Name","Platform","Year","Genre","Publisher","Region","Sales"]
                     if c in long.columns]
st.dataframe(long[long_preview_cols].head(10), use_container_width=True, hide_index=True)

st.divider()
st.subheader("Sales by Region × Genre Share")
st.caption("Aggregated from clean_long.csv — total sales per region/genre and percentage share within each region.")
rg_agg = long.groupby(["Region","Genre"])["Sales"].sum().reset_index()
rg_totals = rg_agg.groupby("Region")["Sales"].transform("sum")
rg_agg["Share_%"] = (rg_agg["Sales"] / rg_totals * 100).round(2)
rg_agg["Sales_M"] = rg_agg["Sales"].round(2)
rg_pivot = rg_agg.pivot_table(index="Genre", columns="Region", values="Share_%", aggfunc="sum").round(2)
st.dataframe(rg_pivot, use_container_width=True)

# =============================================================================
# SECTION 05 — Distribution
# =============================================================================
st.markdown('<div id="distribution" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("05", "DISTRIBUTION")

sel_col = st.selectbox("Select sales column", SALES_COLS, index=4)
series  = df[sel_col].dropna()

q1, q3   = series.quantile(0.25), series.quantile(0.75)
iqr      = q3 - q1
outliers = int(((series < q1-1.5*iqr) | (series > q3+1.5*iqr)).sum())
_, p_norm = sci_stats.normaltest(series)

s1, s2, s3, s4, s5 = st.columns(5)
with s1: kpi_card("Mean",         f"{series.mean():.3f}M",    sel_col,      C_CYAN)
with s2: kpi_card("Median",       f"{series.median():.3f}M",  sel_col,      C_VIOLET)
with s3: kpi_card("Skewness",     f"{series.skew():.2f}",     "Right tail",  C_AMBER)
with s4: kpi_card("Kurtosis",     f"{series.kurtosis():.1f}", "Excess",      C_CORAL)
with s5: kpi_card("IQR Outliers", f"{outliers:,}",            "1.5x IQR",   C_EMERALD)

st.caption(f"D'Agostino normality p = {p_norm:.2e} — "
           f"{'NOT normal (p < 0.05)' if p_norm < 0.05 else 'Normal (p ≥ 0.05)'}")

col1, col2 = st.columns(2)
with col1:
    fig_h = px.histogram(df, x=sel_col, nbins=80, log_y=True,
                         labels={sel_col: f"{sel_col} (M)"},
                         color_discrete_sequence=[C_CYAN])
    fig_h.update_traces(marker_line_width=0)
    fig_h.update_layout(bargap=0.04)
    style_fig(fig_h, title=f"{sel_col} Distribution (log y-axis)", height=360)
    st.plotly_chart(fig_h, use_container_width=True)
with col2:
    fig_b = px.box(df, y=sel_col, points="outliers",
                   labels={sel_col: f"{sel_col} (M)"},
                   color_discrete_sequence=[C_CORAL])
    style_fig(fig_b, title=f"{sel_col} Box Plot", height=360)
    st.plotly_chart(fig_b, use_container_width=True)

st.divider()
st.subheader("Distribution Summary (all sales columns)")
st.dataframe(dist_summary, use_container_width=True, hide_index=True)

# =============================================================================
# SECTION 06 — Statistics
# =============================================================================
st.markdown('<div id="statistics" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("06", "STATISTICS")

# Pre-compute all test values
jp_na_data  = long[long["Region"].isin(["JP","NA"]) & (long["Sales"] > 0)]
contingency = pd.crosstab(jp_na_data["Genre"], jp_na_data["Region"])
chi2, p_chi2, dof, _ = sci_stats.chi2_contingency(contingency)
n_ct = contingency.values.sum()
cramers_v = np.sqrt(chi2 / (n_ct * (min(contingency.shape)-1)))

top5_plat = ["PS2","X360","PS3","Wii","DS"]
kw_df  = wide[wide["Platform"].isin(top5_plat)][["Platform","Global_Sales"]]
groups = [kw_df[kw_df["Platform"]==p]["Global_Sales"].values for p in top5_plat]
h_stat, p_kw = sci_stats.kruskal(*groups)

reg_df = df[["NA_Sales","EU_Sales","Global_Sales"]].dropna()
X_reg  = sm.add_constant(reg_df[["NA_Sales","EU_Sales"]])
model  = sm.OLS(reg_df["Global_Sales"], X_reg).fit()

rng  = np.random.default_rng(42)
boot = [np.median(rng.choice(df["Global_Sales"].values, size=len(df), replace=True))
        for _ in range(1000)]
ci_lo, ci_hi = np.percentile(boot, [2.5, 97.5])

r1c1, r1c2 = st.columns(2)
r2c1, r2c2 = st.columns(2)
with r1c1:
    st.markdown(f"""<div class="stat-card">
  <div class="stat-title">Chi-square: Genre distribution JP vs NA</div>
  <div class="sig-pill">p &lt; 0.001 &bull; Significant</div>
  <div class="stat-metric" style="color:{C_CYAN};">&chi;&sup2; = {chi2:.1f}</div>
  <div class="stat-detail">df = {dof} &bull; p = {p_chi2:.2e} &bull; Cramer's V = {cramers_v:.3f}</div>
  <div class="stat-takeaway">Japan and NA have significantly different genre preferences. Role-Playing dominates JP; Action dominates NA. Moderate effect size (V = 0.25).</div>
</div>""", unsafe_allow_html=True)
with r1c2:
    st.markdown(f"""<div class="stat-card">
  <div class="stat-title">Kruskal-Wallis: Global Sales across Top 5 Platforms</div>
  <div class="sig-pill">p &lt; 0.001 &bull; Significant</div>
  <div class="stat-metric" style="color:{C_VIOLET};">H = {h_stat:.2f}</div>
  <div class="stat-detail">p = {p_kw:.2e} &bull; Platforms: PS2, X360, PS3, Wii, DS</div>
  <div class="stat-takeaway">DS median = 0.11M vs X360/PS3 at 0.29M. Significant differences in sales distributions across platforms confirm platform matters.</div>
</div>""", unsafe_allow_html=True)
with r2c1:
    st.markdown(f"""<div class="stat-card">
  <div class="stat-title">Linear Regression: Global_Sales ~ NA + EU</div>
  <div class="sig-pill">R&sup2; = {model.rsquared:.4f} &bull; Strong fit</div>
  <div class="stat-metric" style="color:{C_AMBER};">R&sup2; = {model.rsquared:.3f}</div>
  <div class="stat-detail">NA coeff = {model.params['NA_Sales']:.4f} &bull; EU coeff = {model.params['EU_Sales']:.4f} &bull; Intercept = {model.params['const']:.4f}</div>
  <div class="stat-takeaway">NA + EU sales explain 96.5% of variance in Global Sales. Each additional 1M NA units predicts ~1.15M more global sales.</div>
</div>""", unsafe_allow_html=True)
with r2c2:
    st.markdown(f"""<div class="stat-card">
  <div class="stat-title">Bootstrap 95% CI &mdash; Median Global Sales</div>
  <div class="sig-pill">1,000 resamples &bull; Stable</div>
  <div class="stat-metric" style="color:{C_EMERALD};">{df['Global_Sales'].median():.4f}M</div>
  <div class="stat-detail">95% CI: [{ci_lo:.4f}M, {ci_hi:.4f}M] &bull; seed = 42</div>
  <div class="stat-takeaway">Tight confidence interval confirms median is reliable. Most games sell under 0.20M; mega-hits skew the mean upward.</div>
</div>""", unsafe_allow_html=True)

st.divider()
fig_ct = px.bar(contingency.reset_index().melt(id_vars="Genre"),
                x="Genre", y="value", color="Region", barmode="group",
                labels={"value": "Title count"},
                color_discrete_map={"JP": C_VIOLET, "NA": C_CYAN})
fig_ct.update_layout(xaxis_tickangle=-30)
style_fig(fig_ct, title="Genre Count of Non-Zero Sales Titles: JP vs NA", height=360)
st.plotly_chart(fig_ct, use_container_width=True)

fig_kw = px.box(kw_df, x="Platform", y="Global_Sales", points="outliers", color="Platform",
                color_discrete_sequence=[C_CORAL if p=="PS2" else PALETTE[i] for i,p in enumerate(top5_plat)],
                category_orders={"Platform": top5_plat},
                labels={"Global_Sales": "Global Sales (M)"})
style_fig(fig_kw, title="Global Sales Distribution: Top 5 Platforms (Kruskal-Wallis)", height=360)
st.plotly_chart(fig_kw, use_container_width=True)

# =============================================================================
# SECTION 07 — Correlation
# =============================================================================
st.markdown('<div id="correlation" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("07", "CORRELATION")

st.subheader("NA Sales drives Global Sales (r = 0.941); JP is the structural outlier")
corr_method = st.radio("Correlation method", ["pearson","spearman"], horizontal=True)
corr = df[SALES_COLS].corr(method=corr_method).round(3)
colorscale = [[0.0, C_CORAL], [0.5, "rgba(15,23,42,0.9)"], [1.0, C_CYAN]]
fig_corr = go.Figure(go.Heatmap(
    z=corr.values, x=corr.columns.tolist(), y=corr.index.tolist(),
    colorscale=colorscale, zmid=0, zmin=-1, zmax=1,
    text=corr.values.round(3), texttemplate="%{text}",
    textfont={"size":11,"color":C_TEXT}, showscale=True,
))
fig_corr.update_layout(xaxis_tickangle=-30)
style_fig(fig_corr, title=f"{corr_method.capitalize()} Correlation Matrix — Sales Columns", height=430)
st.plotly_chart(fig_corr, use_container_width=True)

st.markdown(f"""
<div class="bento-card" style="margin-top:4px;">
  <div style="font-family:'Space Grotesk',sans-serif;font-size:0.9rem;font-weight:700;
              color:{C_TEXT};margin-bottom:8px;">JP ↔ NA Flip: Pearson vs Spearman</div>
  <div style="font-size:0.84rem;color:#94A3B8;line-height:1.7;">
    <b style="color:{C_CYAN};">Pearson JP-NA = +0.451</b> — inflated by shared mega-hits whose large
    absolute values dominate both markets simultaneously (e.g. Pokémon, Mario Kart).<br>
    <b style="color:{C_VIOLET};">Spearman JP-NA = −0.226</b> — rank-order correlation strips those
    outliers, revealing that when NA ranks a genre highly, JP tends to rank it <em>low</em>, and
    vice versa. This confirms Japan is a <b style="color:{C_TEXT};">structurally distinct market</b>
    — not just a smaller version of NA.<br><br>
    <span style="font-size:0.76rem;color:#64748B;">
      ⚠ Correlation ≠ causation. High NA/Global correlation reflects market size dominance,
      not a causal mechanism.
    </span>
  </div>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# SECTION 08 — Visualisation
# =============================================================================
st.markdown('<div id="visualisation" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("08", "VISUALISATION")

st.subheader("PS2 outsells every platform — nearly 300M ahead of second place")
top10_p = (df.groupby("Platform")["Global_Sales"].sum()
           .sort_values(ascending=False).head(10).reset_index()
           .sort_values("Global_Sales"))
bar_colors = [C_CORAL if p == "PS2" else C_CYAN for p in top10_p["Platform"]]
fig_plat = go.Figure(go.Bar(
    x=top10_p["Global_Sales"], y=top10_p["Platform"], orientation="h",
    marker_color=bar_colors,
    text=top10_p["Global_Sales"].apply(lambda v: f"{v:.0f}M"),
    textposition="outside", textfont=dict(color=C_TEXT, size=11),
))
fig_plat.update_layout(xaxis=dict(range=[0, top10_p["Global_Sales"].max()*1.18]))
style_fig(fig_plat, title="Top 10 Platforms by Total Global Sales (PS2 highlighted coral)", height=430)
st.plotly_chart(fig_plat, use_container_width=True)

st.divider()
st.subheader("Action and Sports dominate NA/EU — Role-Playing rules Japan")
pivot_pct = df_long_all.groupby(["Region","Genre"])["Sales"].sum().reset_index()
region_totals = pivot_pct.groupby("Region")["Sales"].transform("sum")
pivot_pct["Share_%"] = (pivot_pct["Sales"] / region_totals * 100).round(2)
region_order = ["NA","EU","JP","Other"]
fig_stack = px.bar(pivot_pct[pivot_pct["Region"].isin(region_order)],
                   x="Region", y="Share_%", color="Genre",
                   labels={"Share_%": "% of Regional Sales"},
                   category_orders={"Region": region_order},
                   color_discrete_sequence=PALETTE)
fig_stack.update_layout(barmode="stack", legend_title="Genre")
style_fig(fig_stack, title="Stacked Genre Share (%) by Region", height=420)
st.plotly_chart(fig_stack, use_container_width=True)

st.divider()
st.subheader("Action's rise peaks ~2008–2009, mirroring the HD console generation")
top5_g = (df.groupby("Genre")["Global_Sales"].sum()
          .sort_values(ascending=False).head(5).index.tolist())
trend = (df[df["Genre"].isin(top5_g)]
         .groupby(["Year","Genre"])["Global_Sales"].sum().reset_index())
fig_trend = px.line(trend, x="Year", y="Global_Sales", color="Genre",
                    labels={"Global_Sales": "Total Sales (M)"},
                    markers=True, color_discrete_sequence=PALETTE)
style_fig(fig_trend, title="Annual Global Sales by Genre (Top 5) — 1980–2016", height=400)
st.plotly_chart(fig_trend, use_container_width=True)

st.divider()
st.subheader("Top 15 Publishers — Nintendo leads by over 400M")
pub_sales = (df.groupby("Publisher")["Global_Sales"].sum()
             .sort_values(ascending=False).head(15).reset_index()
             .sort_values("Global_Sales"))
pub_colors = [C_CORAL if p == "Nintendo" else C_CYAN for p in pub_sales["Publisher"]]
fig_pub = go.Figure(go.Bar(
    x=pub_sales["Global_Sales"], y=pub_sales["Publisher"], orientation="h",
    marker_color=pub_colors,
    text=pub_sales["Global_Sales"].apply(lambda v: f"{v:.0f}M"),
    textposition="outside", textfont=dict(color=C_TEXT, size=11),
))
fig_pub.update_layout(xaxis=dict(range=[0, pub_sales["Global_Sales"].max()*1.18]))
style_fig(fig_pub, title="Top 15 Publishers by Total Global Sales (Nintendo highlighted)", height=520)
st.plotly_chart(fig_pub, use_container_width=True)

st.divider()
st.subheader("Genre Breakdown per Publisher")
top15_pubs = pub_sales["Publisher"].tolist()
pub_genre  = (df[df["Publisher"].isin(top15_pubs)]
              .groupby(["Publisher","Genre"])["Global_Sales"].sum().reset_index())
fig_pg = px.bar(pub_genre, x="Global_Sales", y="Publisher", color="Genre",
                barmode="stack", labels={"Global_Sales": "Total Sales (M)"},
                category_orders={"Publisher": top15_pubs},
                height=580, orientation="h",
                color_discrete_sequence=PALETTE)
fig_pg.update_layout(legend_title="Genre")
style_fig(fig_pg, title="Genre Breakdown for Top 15 Publishers", height=580)
st.plotly_chart(fig_pg, use_container_width=True)

st.divider()
st.subheader("Publisher Detail Table")
pub_table = (
    df[df["Publisher"].isin(top15_pubs)]
    .groupby("Publisher")
    .agg(
        Total_Sales         =("Global_Sales","sum"),
        Titles              =("Name","nunique"),
        Top_Genre           =("Genre",    lambda x: x.value_counts().index[0]),
        Top_Platform        =("Platform", lambda x: x.value_counts().index[0]),
        Avg_Sales_Per_Title =("Global_Sales","mean"),
    )
    .round(3).sort_values("Total_Sales", ascending=False).reset_index()
)
st.dataframe(pub_table, use_container_width=True, hide_index=True)

# =============================================================================
# SECTION 09 — Insights
# =============================================================================
st.markdown('<div id="insights" class="scroll-section"></div>', unsafe_allow_html=True)
section_divider("09", "INSIGHTS")

st.subheader("5 Key Insights")
insights = [
    ("01", "PS2 is the undisputed sales leader",
     "08 Visualisation — Top 10 Platforms chart",
     "PS2 generated <b>1,233M</b> in global sales — nearly 300M more than second-place "
     "Xbox 360 (970M). Any strategy targeting maximum addressable market should study "
     "the PS2 era's breadth of titles and pricing.", C_CYAN),
    ("02", "Action and Sports capture over 30% of all global sales",
     "08 Visualisation — Stacked Genre Share chart",
     "Action alone accounts for <b>1,723M</b> (21% of total). Combined with Sports (1,309M), "
     "two genres represent nearly a third of all industry revenue.", C_VIOLET),
    ("03", "Japan is a structurally different market",
     "07 Correlation heatmap + 08 Visualisation — Genre Share",
     "JP Sales correlates at only <b>r = 0.613</b> with Global Sales (vs 0.941 for NA). "
     "Spearman JP-NA = <b>−0.226</b>. Role-Playing outsells Action in Japan — the only region.", C_AMBER),
    ("04", "NA and EU predict global performance with 96.5% accuracy",
     "06 Statistics — Linear Regression results",
     "A two-variable regression achieves <b>R² = 0.965</b>. Tracking NA + EU gives a "
     "near-complete picture of global outcomes without needing any other data.", C_EMERALD),
    ("05", "The industry peaked ~2008–2009 and contracted sharply",
     "08 Visualisation — Genre Trends Over Time",
     "Total annual sales peaked in the Wii/DS era and declined through 2016, reflecting "
     "market consolidation and the rise of mobile gaming.", C_CORAL),
]
for num, ititle, ref, body, color in insights:
    st.markdown(f"""
<div class="insight-card" style="border-left-color:{color};">
  <div class="insight-num">Insight {num}</div>
  <div class="insight-title">{ititle}</div>
  <div class="insight-ref">Chart reference: {ref}</div>
  <div class="insight-body">{body}</div>
</div>""", unsafe_allow_html=True)

st.divider()
li1, li2 = st.columns(2)
with li1:
    st.markdown("""<div class="bento-card">
<div class="kpi-label" style="margin-bottom:12px;">Limitations</div>
<ul style="color:#94A3B8;font-size:0.83rem;line-height:1.8;padding-left:1.2rem;margin:0;">
  <li>Data ends at 2016 — mobile, digital, and subscription revenue excluded.</li>
  <li>Correlation ≠ causation. NA/EU dominance reflects market size.</li>
  <li>VGChartz figures are crowd-sourced, not publisher-audited.</li>
  <li>Publisher consolidation untracked across years.</li>
</ul>
</div>""", unsafe_allow_html=True)
with li2:
    st.markdown("""<div class="bento-card">
<div class="kpi-label" style="margin-bottom:12px;">Recommendations</div>
<ol style="color:#94A3B8;font-size:0.83rem;line-height:1.8;padding-left:1.2rem;margin:0;">
  <li>Prioritise NA and EU launch quality — the two statistical engines of global sales. Treat Japan as a separate P&amp;L with localised RPG focus.</li>
  <li>Extend with digital sales data (Steam, PSN, eShop) to cover post-2016 and re-test NA/EU dominance in the streaming era.</li>
</ol>
</div>""", unsafe_allow_html=True)

st.divider()
st.subheader("Download Cleaned Data")
csv_bytes = wide.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download clean_wide.csv",
    data=csv_bytes,
    file_name="vgsales_clean.csv",
    mime="text/csv",
)
st.caption(f"File contains {len(wide):,} rows × {wide.shape[1]} columns "
           "(1980–2016, no sidebar filters applied).")
