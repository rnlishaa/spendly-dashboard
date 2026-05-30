import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from scipy import stats
import warnings
import os
import base64
warnings.filterwarnings('ignore')

# ── Page config — HARUS PALING ATAS ──────────────────────────
st.set_page_config(
    page_title="Spendly Dashboard",
    page_icon="💰",
    layout="wide"
)

# ── Font loader via base64 ────────────────────────────────────
def load_font_css():
    font_files = {
        'CalSans-SemiBold': ('fonts/CalSans-SemiBold.otf', 'opentype',  'CalSans',  '600'),
        'Poppins-Regular':  ('fonts/Poppins-Regular.ttf',  'truetype',  'Poppins',  '400'),
        'Poppins-Medium':   ('fonts/Poppins-Medium.ttf',   'truetype',  'Poppins',  '500'),
        'Poppins-SemiBold': ('fonts/Poppins-SemiBold.ttf', 'truetype',  'Poppins',  '600'),
        'Poppins-Bold':     ('fonts/Poppins-Bold.ttf',     'truetype',  'Poppins',  '700'),
    }
    css = "<style>"
    for _, (path, fmt, family, weight) in font_files.items():
        try:
            with open(path, 'rb') as f:
                b64 = base64.b64encode(f.read()).decode()
            css += f"""
            @font-face {{
                font-family: '{family}';
                src: url('data:font/{fmt};base64,{b64}') format('{fmt}');
                font-weight: {weight};
            }}"""
        except FileNotFoundError:
            pass
    css += "</style>"
    return css

st.markdown(load_font_css(), unsafe_allow_html=True)

# ── matplotlib font setup ─────────────────────────────────────
font_dir = 'fonts'
if os.path.exists(font_dir):
    for f in os.listdir(font_dir):
        if f.endswith(('.ttf', '.otf')):
            fm.fontManager.addfont(os.path.join(font_dir, f))
plt.rcParams['font.family']        = 'Poppins'
plt.rcParams['axes.spines.top']    = False
plt.rcParams['axes.spines.right']  = False
plt.rcParams['axes.grid']          = True
plt.rcParams['grid.alpha']         = 0.15
plt.rcParams['grid.linestyle']     = '--'

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
/* Main title */
.main-title {
    font-family: 'CalSans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 2.2rem !important;
    background: linear-gradient(90deg, #040081, #540157, #C04800);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 4px !important;
    line-height: 1.2 !important;
    padding: 0 !important;
}
/* Base font */
html, body, [class*="css"], p, span, div, label, button, li {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 400;
}

/* Background */
.stApp {
    background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 50%, #f1f3f5 100%);
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #040081 0%, #540157 55%, #C04800 100%) !important;
}
[data-testid="stSidebar"] * {
    color: white !important;
    font-family: 'Poppins', sans-serif !important;
}
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(255,255,255,0.15) !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    color: white !important;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 500 !important;
}
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.2) !important;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: white;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.07);
    border: 1px solid rgba(0,0,0,0.05);
}
[data-testid="metric-container"] label {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    color: #6c757d !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1.8rem !important;
}
[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 500 !important;
}

/* Tabs — center */
.stTabs [data-baseweb="tab-list"] {
    background: white;
    border-radius: 14px;
    padding: 5px 8px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    display: flex;
    justify-content: center;
    gap: 4px;
    width: fit-content;
    margin: 0 auto 16px auto;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    padding: 8px 22px !important;
    white-space: nowrap !important;
    min-width: fit-content !important;
    color: #040081 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, #040081, #540157) !important;
    color: white !important;
}

/* Section headings — CalSans + gradient */
h1, h2, h3 {
    font-family: 'CalSans', sans-serif !important;
    font-weight: 600 !important;
}
.section-title {
    font-family: 'CalSans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1.4rem !important;
    background: linear-gradient(90deg, #040081, #540157, #C04800);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 8px 0 16px 0;
    display: block;
}

/* Divider */
hr { border-color: rgba(0,0,0,0.08) !important; }

/* Alert */
.stAlert {
    border-radius: 12px !important;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 400 !important;
}

/* Blockquote insight */
blockquote {
    border-left: 3px solid #540157;
    padding-left: 12px;
    color: #495057;
    font-family: 'Poppins', sans-serif !important;
    font-weight: 400 !important;
}
            /* Force judul pakai CalSans bold */
.main h1, .main [data-testid="stMarkdownContainer"] h1 {
    font-family: 'CalSans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 2.2rem !important;
}

/* Force angka metric pakai Poppins SemiBold */
[data-testid="stMetricValue"] > div {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 600 !important;
    font-size: 1.9rem !important;
    color: #1a1a2e !important;
}
/* Label metric */
[data-testid="stMetricLabel"] > div {
    font-family: 'Poppins', sans-serif !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    color: #6c757d !important;
}

/* Kotak metric card */
[data-testid="metric-container"] {
    background: white !important;
    border-radius: 16px !important;
    padding: 24px 20px !important;
    box-shadow: 0 2px 16px rgba(4,0,129,0.08) !important;
    border: 1.5px solid rgba(4,0,129,0.08) !important;
}
</style>
""", unsafe_allow_html=True)

# helper untuk section title
def section_title(text):
    st.markdown(f'<span class="section-title">{text}</span>', unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv('spendly_final.csv')
    df_exp = df[df['type'] == 0].copy()

    cat_map = {
        0: 'Food & Beverage',
        1: 'Housing & Utilities',
        2: 'Communication',
        3: 'Lifestyle & Entertainment',
        4: 'Shopping',
        6: 'Household',
        7: 'Transportation'
    }

    def label_status(r):
        if r <= 0.60:   return 'Aman'
        elif r <= 0.85: return 'Hati-Hati'
        else:           return 'Boros'

    df_exp['financial_status'] = df_exp['spending_ratio'].apply(label_status)
    df_exp['category_name']    = df_exp['category'].map(cat_map)
    df_exp['ym'] = (df_exp['Year'].astype(str) + '-' +
                    df_exp['Month'].astype(str).str.zfill(2))
    return df_exp, cat_map

df_exp, cat_map = load_data()

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:10px 0 20px 0;'>
        <div style='font-size:40px'>💰</div>
        <div style='font-family:CalSans,sans-serif; font-size:22px;
                    font-weight:600; letter-spacing:1px;'>SPENDLY</div>
        <div style='font-size:11px; opacity:0.75; margin-top:2px;
                    font-family:Poppins,sans-serif;'>Spending Analysis Dashboard</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    st.markdown("<p style='font-family:Poppins,sans-serif; font-weight:600; font-size:14px;'>Filter Data</p>",
                unsafe_allow_html=True)

    year_options = ['Semua'] + [str(y) for y in sorted(df_exp['Year'].unique())]
    selected_year_str = st.selectbox("Year", year_options)

    month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
                   7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
    month_options = ['Semua'] + [month_names[m] for m in sorted(df_exp['Month'].unique())]
    selected_month_str = st.selectbox("Month", month_options)

    cat_options = ['Semua'] + [cat_map[k] for k in sorted(cat_map.keys())]
    selected_cat_str = st.selectbox("Category", cat_options)

    df_f = df_exp.copy()
    if selected_year_str != 'Semua':
        df_f = df_f[df_f['Year'] == int(selected_year_str)]
    if selected_month_str != 'Semua':
        month_reverse = {v: k for k, v in month_names.items()}
        df_f = df_f[df_f['Month'] == month_reverse[selected_month_str]]
    if selected_cat_str != 'Semua':
        cat_reverse = {v: k for k, v in cat_map.items()}
        df_f = df_f[df_f['category'] == cat_reverse[selected_cat_str]]

    st.divider()
    st.markdown(f"<p style='font-family:Poppins,sans-serif; font-weight:600; font-size:13px;'>"
                f"Transactions: {len(df_f):,}</p>", unsafe_allow_html=True)
    st.markdown(f"<p style='font-family:Poppins,sans-serif; font-size:12px;'>"
                f"Period: {df_f['Year'].min()} – {df_f['Year'].max()}</p>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<div style='font-size:10px; opacity:0.6; text-align:center; font-family:Poppins,sans-serif;'>"
                "Capstone CC26-PRU446<br>Coding Camp 2026 × DBS Foundation</div>",
                unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────
st.markdown("""
<div style='margin-bottom:8px;'>
    <p class='main-title'>Spendly — Spending Analysis Dashboard</p>
    <p style='color:#6c757d; font-family:Poppins,sans-serif;
              font-weight:400; font-size:13px; margin:0;'>
        Personal finance insights · Capstone Project CC26-PRU446 ·
        Coding Camp 2026 powered by DBS Foundation
    </p>
</div>
""", unsafe_allow_html=True)

# ── Metrics ───────────────────────────────────────────────────
total_expense   = df_f['amount'].sum()
avg_budget      = df_f['month_budget'].median()
total_months    = df_f['ym'].nunique()
avg_monthly_exp = total_expense / total_months if total_months > 0 else 0
avg_ratio       = df_f['spending_ratio'].mean()
avg_daily       = df_f.groupby(['Year','Month','Day'])['amount'].sum().mean()

def kpi_card(label, value, sub, color='#10B981'):
    return f"""
    <div style='
        background: white;
        border-radius: 16px;
        padding: 20px 24px;
        box-shadow: 0 2px 16px rgba(4,0,129,0.08);
        border: 1.5px solid rgba(4,0,129,0.06);
        border-top: 4px solid {color};
        min-height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    '>
        <p style='font-family:Poppins,sans-serif; font-weight:500;
                  font-size:13px; color:#6c757d; margin:0 0 8px 0;
                  white-space:nowrap; overflow:hidden;
                  text-overflow:ellipsis;'>{label}</p>
        <p style='font-family:Poppins,sans-serif; font-weight:600;
                  font-size:1.75rem; color:#1a1a2e; margin:0 0 4px 0;
                  line-height:1.2; white-space:nowrap;'>{value}</p>
        <p style='font-family:Poppins,sans-serif; font-weight:400;
                  font-size:12px; color:{color}; margin:0;'>{sub}</p>
    </div>
    """

status_color = '#EF4444' if avg_ratio > 0.85 else ('#F59E0B' if avg_ratio > 0.60 else '#10B981')
status_text  = '⚠️ Over Budget' if avg_ratio > 0.85 else ('🟡 Watch Out' if avg_ratio > 0.60 else '✅ Safe')

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.markdown(kpi_card("Total Expense",
                         f"Rp {total_expense/1e6:.1f}M",
                         f"{total_months} months of data",
                         '#040081'), unsafe_allow_html=True)
with c2:
    st.markdown(kpi_card("Avg Monthly Budget",
                         f"Rp {avg_budget/1e6:.1f}M",
                         "median budget per month",
                         '#540157'), unsafe_allow_html=True)
with c3:
    st.markdown(kpi_card("Avg Monthly Expense",
                         f"Rp {avg_monthly_exp/1e6:.1f}M",
                         f"{avg_monthly_exp/avg_budget*100:.1f}% of budget",
                         '#C04800'), unsafe_allow_html=True)
with c4:
    st.markdown(kpi_card("Avg Daily Expense",
                         f"Rp {avg_daily/1e3:.0f}K",
                         "per transaction day",
                         '#040081'), unsafe_allow_html=True)
with c5:
    st.markdown(kpi_card("Avg Spending Ratio",
                         f"{avg_ratio*100:.1f}%",
                         status_text,
                         status_color), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.divider()

# ── Color palette ─────────────────────────────────────────────
COLORS = {
    'primary'  : '#040081',
    'secondary': '#540157',
    'accent'   : '#C04800',
    'green'    : '#10B981',
    'yellow'   : '#F59E0B',
    'red'      : '#EF4444',
    'gray'     : '#6c757d',
}
GRAD = [COLORS['primary'], '#1a0090', '#2d0099',
        COLORS['secondary'], '#7a0175', '#a00160',
        COLORS['accent'], '#e05500']

def style_ax(ax, title):
    ax.set_title(title, fontsize=13, fontweight='semibold',
                 pad=12, color='#1a1a2e', fontfamily='Poppins')
    ax.tick_params(labelsize=9)
    ax.set_facecolor('#fafafa')

# ── Tabs ──────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈  Monthly Trend",
    "🏷️  Categories",
    "🚦  Financial Status",
    "🧪  A/B Testing",
    "🔮  Predictive Insights"
])

# ── Tab 1 ─────────────────────────────────────────────────────
with tab1:
    section_title("Monthly Spending Trend")
    monthly = df_f.groupby('ym')['amount'].sum().reset_index()
    monthly['amount_m'] = monthly['amount'] / 1e6

    fig1, ax1 = plt.subplots(figsize=(13, 4))
    fig1.patch.set_facecolor('#fafafa')
    ax1.plot(monthly['ym'], monthly['amount_m'],
             marker='o', color=COLORS['primary'], linewidth=2.5, markersize=6)
    ax1.axhline(avg_budget/1e6, color=COLORS['red'], linestyle='--',
                linewidth=1.5, label=f'Avg Budget (Rp {avg_budget/1e6:.1f}M)')
    ax1.fill_between(monthly['ym'], monthly['amount_m'],
                     alpha=0.08, color=COLORS['primary'])
    ax1.set_ylabel('IDR (Million)', fontsize=10)
    ax1.tick_params(axis='x', rotation=45, labelsize=8)
    ax1.legend(fontsize=9)
    style_ax(ax1, 'Monthly Spending vs Budget')
    plt.tight_layout()
    st.pyplot(fig1)
    plt.close()

    st.markdown("> **Insight:** Monitor monthly spending trends against budget to identify "
                "months where expenses spike beyond the safe threshold.")

# ── Tab 2 ─────────────────────────────────────────────────────
with tab2:
    section_title("Spending Distribution by Category")
    col1, col2 = st.columns(2)

    cat_total = df_f.groupby('category_name')['amount'].sum().sort_values(ascending=True)
    cat_freq  = df_f.groupby('category_name').size().sort_values(ascending=True)
    gc = GRAD[:len(cat_total)]

    with col1:
        fig2, ax2 = plt.subplots(figsize=(7, 4.5))
        fig2.patch.set_facecolor('#fafafa')
        bars = ax2.barh(cat_total.index, cat_total.values/1e6,
                        color=gc, edgecolor='white', linewidth=0.5)
        for bar in bars:
            ax2.text(bar.get_width()+0.1, bar.get_y()+bar.get_height()/2,
                     f'{bar.get_width():.1f}M', va='center', fontsize=8,
                     color=COLORS['gray'])
        ax2.set_xlabel('IDR Million', fontsize=10)
        style_ax(ax2, 'Total Amount per Category')
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()

    with col2:
        fig3, ax3 = plt.subplots(figsize=(7, 4.5))
        fig3.patch.set_facecolor('#fafafa')
        bars2 = ax3.barh(cat_freq.index, cat_freq.values,
                         color=gc, edgecolor='white', linewidth=0.5)
        for bar in bars2:
            ax3.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
                     f'{int(bar.get_width())}', va='center', fontsize=8,
                     color=COLORS['gray'])
        ax3.set_xlabel('Number of Transactions', fontsize=10)
        style_ax(ax3, 'Transaction Frequency per Category')
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close()

    st.markdown("> **Insight:** Housing & Utilities dominates total nominal due to recurring "
                "large payments, while Food & Beverage leads in transaction frequency — "
                "occurring almost daily.")

# ── Tab 3 ─────────────────────────────────────────────────────
with tab3:
    section_title("Financial Status & Daily Spending Pattern")
    col3, col4 = st.columns(2)

    status_counts = df_f['financial_status'].value_counts()
    sc = [{'Aman':COLORS['green'],'Hati-Hati':COLORS['yellow'],
            'Boros':COLORS['red']}.get(x,'#ccc') for x in status_counts.index]

    with col3:
        fig4, ax4 = plt.subplots(figsize=(6, 4.5))
        fig4.patch.set_facecolor('#fafafa')
        bars3 = ax4.bar(status_counts.index, status_counts.values,
                        color=sc, edgecolor='white', linewidth=0.5, width=0.5)
        for bar, val in zip(bars3, status_counts.values):
            ax4.text(bar.get_x()+bar.get_width()/2, bar.get_height()+2,
                     f'{val:,}\n({val/len(df_f)*100:.1f}%)',
                     ha='center', fontsize=9, color=COLORS['gray'])
        ax4.set_ylabel('Number of Transactions', fontsize=10)
        style_ax(ax4, 'Transaction Count by Financial Status')
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close()

    with col4:
        daily_avg = df_f.groupby('Day')['amount'].mean()
        fig5, ax5 = plt.subplots(figsize=(6, 4.5))
        fig5.patch.set_facecolor('#fafafa')
        bc = [COLORS['red'] if d<=10 else (COLORS['yellow'] if d<=20 else COLORS['green'])
              for d in daily_avg.index]
        ax5.bar(daily_avg.index, daily_avg.values/1e3,
                color=bc, edgecolor='white', linewidth=0.3)
        ax5.set_xlabel('Date of Month', fontsize=10)
        ax5.set_ylabel('Avg Amount (IDR Thousand)', fontsize=10)
        ax5.set_xticks(range(1, 32))
        ax5.tick_params(axis='x', labelsize=7)
        style_ax(ax5, 'Avg Spending per Date of Month')
        plt.tight_layout()
        st.pyplot(fig5)
        plt.close()

    st.caption("🔴 Early Month (1–10)  🟡 Mid Month (11–20)  🟢 Late Month (21–31)")
    st.markdown("> **Insight:** Spending peaks at the beginning of the month and gradually "
                "decreases, confirming impulsive spending behavior in early days.")

# ── Tab 4 ─────────────────────────────────────────────────────
with tab4:
    section_title("A/B Testing — Early vs Late Month Behavior")

    grp_A = df_f[df_f['Day'] <= 10]
    grp_B = df_f[df_f['Day'] >= 21]
    freq_A = grp_A.groupby(['Year','Month','Day']).size().reset_index(name='freq')
    freq_B = grp_B.groupby(['Year','Month','Day']).size().reset_index(name='freq')
    amt_A  = grp_A.groupby(['Year','Month','Day'])['amount'].sum().reset_index(name='total')
    amt_B  = grp_B.groupby(['Year','Month','Day'])['amount'].sum().reset_index(name='total')

    _, p_freq = stats.mannwhitneyu(freq_A['freq'], freq_B['freq'], alternative='two-sided')
    _, p_amt  = stats.mannwhitneyu(amt_A['total'], amt_B['total'], alternative='two-sided')

    ca1, ca2, ca3, ca4 = st.columns(4)
    ca1.metric("Avg Transactions/Day — Early", f"{freq_A['freq'].mean():.2f}")
    ca2.metric("Avg Transactions/Day — Late",  f"{freq_B['freq'].mean():.2f}",
               delta=f"{((freq_B['freq'].mean()-freq_A['freq'].mean())/freq_A['freq'].mean()*100):.1f}%")
    ca3.metric("Avg Amount/Day — Early", f"Rp {amt_A['total'].mean()/1e6:.2f}M")
    ca4.metric("Avg Amount/Day — Late",  f"Rp {amt_B['total'].mean()/1e6:.2f}M",
               delta=f"{((amt_B['total'].mean()-amt_A['total'].mean())/amt_A['total'].mean()*100):.1f}%")

    st.markdown("")
    cp1, cp2 = st.columns(2)
    cp1.info(f"**Test A — Frequency** · p-value: `{p_freq:.4f}` · α = 0.05\n\n"
             f"{'✅ Reject H₀ — Significant difference' if p_freq < 0.05 else '❌ Fail to Reject H₀'}")
    cp2.info(f"**Test B — Amount** · p-value: `{p_amt:.4f}` · α = 0.05\n\n"
             f"{'✅ Reject H₀ — Significant difference' if p_amt < 0.05 else '❌ Fail to Reject H₀'}")

    fig7, axes = plt.subplots(1, 2, figsize=(12, 4))
    fig7.patch.set_facecolor('#fafafa')
    for ax, da, db, title, ylabel in [
        (axes[0], freq_A['freq'], freq_B['freq'],
         'Daily Transaction Frequency', 'Transactions per Day'),
        (axes[1], amt_A['total']/1e6, amt_B['total']/1e6,
         'Daily Spending Amount', 'Amount (IDR Million)')
    ]:
        ax.boxplot([da, db],
                   labels=['Early Month\n(tgl 1–10)', 'Late Month\n(tgl 21–31)'],
                   patch_artist=True,
                   boxprops=dict(facecolor='white', color=COLORS['primary']),
                   medianprops=dict(color=COLORS['accent'], linewidth=2),
                   whiskerprops=dict(color=COLORS['primary']),
                   capprops=dict(color=COLORS['primary']),
                   flierprops=dict(marker='o', markerfacecolor=COLORS['secondary'],
                                   markersize=4, alpha=0.5))
        ax.set_ylabel(ylabel, fontsize=10)
        style_ax(ax, title)
    plt.tight_layout()
    st.pyplot(fig7)
    plt.close()

    st.markdown("> **Conclusion:** Both tests are statistically significant (p < 0.05). "
                "Users spend **more frequently and in larger amounts** at the beginning "
                "of the month — confirming the Spendly problem statement.")

# ── Tab 5 ─────────────────────────────────────────────────────
with tab5:
    section_title("Predictive Insights & Recommendations")

    monthly_total = df_f.groupby('ym')['amount'].sum()
    last_3_avg    = monthly_total.tail(3).mean() if len(monthly_total) >= 3 else monthly_total.mean()
    trend         = ((monthly_total.tail(3).values[-1] - monthly_total.tail(3).values[0]) / 3
                     if len(monthly_total) >= 3 else 0)
    projected     = last_3_avg + trend
    proj_ratio    = projected / avg_budget

    cp1, cp2, cp3 = st.columns(3)
    cp1.metric("Avg Expense (Last 3 Months)", f"Rp {last_3_avg/1e6:.2f}M")
    cp2.metric("Projected Next Month",        f"Rp {projected/1e6:.2f}M",
               delta=f"{'▲' if trend > 0 else '▼'} Rp {abs(trend)/1e3:.0f}K trend")
    cp3.metric("Projected vs Budget",         f"{proj_ratio*100:.1f}%",
               delta="⚠️ Over Budget" if proj_ratio > 1 else "✅ Within Budget")

    monthly_ratio = df_f.groupby('ym')['spending_ratio'].mean().reset_index()
    fig6, ax6 = plt.subplots(figsize=(13, 3.5))
    fig6.patch.set_facecolor('#fafafa')
    ax6.plot(monthly_ratio['ym'], monthly_ratio['spending_ratio'],
             marker='o', color=COLORS['primary'], linewidth=2.5, markersize=6)
    ax6.axhline(0.60, color=COLORS['green'], linestyle='--',
                linewidth=1.5, label='Aman threshold (0.60)')
    ax6.axhline(0.85, color=COLORS['red'], linestyle='--',
                linewidth=1.5, label='Boros threshold (0.85)')
    ax6.fill_between(monthly_ratio['ym'], monthly_ratio['spending_ratio'],
                     alpha=0.08, color=COLORS['primary'])
    ax6.set_ylabel('Spending Ratio', fontsize=10)
    ax6.tick_params(axis='x', rotation=45, labelsize=8)
    ax6.legend(fontsize=9)
    style_ax(ax6, 'Monthly Spending Ratio Trend')
    plt.tight_layout()
    st.pyplot(fig6)
    plt.close()

    section_title("💡 Recommendations")
    if proj_ratio > 1:
        st.error("🚨 **High Risk:** Projected spending exceeds budget. "
                 "Reduce discretionary spending immediately.")
    elif proj_ratio > 0.85:
        st.warning("⚠️ **Caution:** Spending approaching budget limit. "
                   "Monitor daily expenses closely.")
    else:
        st.success("✅ **On Track:** Spending is within a healthy range. Keep it up!")

    top_cat     = df_f.groupby('category_name')['amount'].sum().idxmax()
    top_cat_amt = df_f.groupby('category_name')['amount'].sum().max()

    st.info(f"""
**Top spending category:** {top_cat} — Rp {top_cat_amt/1e6:.1f}M total

**Actionable tips:**
- 📅 Set a strict daily spending limit at the start of each month
- 🛒 Review **{top_cat}** expenses — your highest spending category
- 📊 Check your spending ratio weekly, not just at month-end
- 💾 Allocate savings **before** spending, not from what's left
- 🔔 Early-month spending is statistically higher — stay disciplined in week 1
    """)

# ── Footer ────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<div style='text-align:center; color:#adb5bd; font-size:12px; "
    "font-family:Poppins,sans-serif;'>"
    "Spendly Dashboard · Capstone Project CC26-PRU446 · "
    "Coding Camp 2026 powered by DBS Foundation</div>",
    unsafe_allow_html=True
)