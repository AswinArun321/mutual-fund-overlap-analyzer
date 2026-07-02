import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

# ── PAGE CONFIGURATION (Must be first) ─────────────────────────
st.set_page_config(page_title="Mutual Fund X-Ray", layout="wide", initial_sidebar_state="expanded")

# ── CUSTOM CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
    /* Import modern font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide Streamlit Default Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #F8FAFC;
        border-right: 1px solid #E2E8F0;
    }
    
    /* Title Styling */
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        color: #0F172A;
        padding-top: 2rem;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.1rem;
        font-weight: 400;
        color: #64748B;
        margin-bottom: 2.5rem;
    }
    
    /* Metric Card Styling */
    div[data-testid="metric-container"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 1.5rem;
        border-radius: 0.75rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
</style>
""", unsafe_allow_html=True)

# ── HEADER ─────────────────────────────────────────────────────
st.markdown('<div class="main-title">Mutual Fund X-Ray </div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Exposing the illusion of diversification in Indian Mutual Funds.</div>', unsafe_allow_html=True)

# ── LOAD DATA ──────────────────────────────────────────────────
fund_holdings_clean = {
    "HDFC Top 100": {"HDFC BANK", "RELIANCE INDUSTRIES", "ICICI BANK", "INFOSYS", "LARSEN & TOUBRO", "ITC", "TCS", "AXIS BANK", "STATE BANK OF INDIA", "BHARTI AIRTEL", "NTPC", "KOTAK MAHINDRA BANK", "HCL TECHNOLOGIES", "MARUTI SUZUKI", "SUN PHARMACEUTICALS"},
    "Mirae Asset Large Cap": {"HDFC BANK", "RELIANCE INDUSTRIES", "ICICI BANK", "INFOSYS", "LARSEN & TOUBRO", "AXIS BANK", "TCS", "STATE BANK OF INDIA", "BHARTI AIRTEL", "ITC", "MARUTI SUZUKI", "HCL TECHNOLOGIES", "TATA MOTORS", "SUN PHARMACEUTICALS"},
    "Axis Bluechip": {"HDFC BANK", "ICICI BANK", "RELIANCE INDUSTRIES", "INFOSYS", "LARSEN & TOUBRO", "TCS", "BAJAJ FINANCE", "AVENUE SUPERMARTS", "MAHINDRA & MAHINDRA", "NESTE INDIA", "CHOLAMANDALAM INVESTMENT", "TITAN COMPANY", "HCL TECHNOLOGIES"},
    "ICICI Pru Bluechip": {"ICICI BANK", "HDFC BANK", "RELIANCE INDUSTRIES", "INFOSYS", "LARSEN & TOUBRO", "AXIS BANK", "MARUTI SUZUKI", "TCS", "BHARTI AIRTEL", "HCL TECHNOLOGIES", "ULTRATECH CEMENT", "SUN PHARMACEUTICALS", "COAL INDIA"},
    "Nippon India Large Cap": {"HDFC BANK", "RELIANCE INDUSTRIES", "ICICI BANK", "INFOSYS", "LARSEN & TOUBRO", "AXIS BANK", "ITC", "STATE BANK OF INDIA", "TCS", "POWER GRID CORP", "BHARTI AIRTEL", "NTPC"},
    "Parag Parikh Flexi Cap": {"HDFC BANK", "POWER GRID CORP", "BAJAJ HOLDINGS", "ITC", "ICICI BANK", "ALPHABET INC", "MICROSOFT CORP", "META PLATFORMS", "AMAZON COM", "MARUTI SUZUKI", "HCL TECHNOLOGIES", "TCS"},
    "Kotak Flexi Cap": {"HDFC BANK", "ICICI BANK", "RELIANCE INDUSTRIES", "LARSEN & TOUBRO", "INFOSYS", "AXIS BANK", "TCS", "MARUTI SUZUKI", "ULTRATECH CEMENT", "LINDE INDIA", "BHARTI AIRTEL", "STATE BANK OF INDIA"},
    "DSP Flexi Cap": {"HDFC BANK", "ICICI BANK", "RELIANCE INDUSTRIES", "INFOSYS", "LARSEN & TOUBRO", "AXIS BANK", "STATE BANK OF INDIA", "TCS", "MARUTI SUZUKI", "BAJAJ FINANCE", "TITAN COMPANY", "KOTAK MAHINDRA BANK"}
}

@st.cache_data
def calculate_overlap_matrix():
    def jaccard_similarity(set_a, set_b):
        if not set_a or not set_b: return 0.0
        return len(set_a & set_b) / len(set_a | set_b)

    fund_names = list(fund_holdings_clean.keys())
    n = len(fund_names)
    matrix = np.zeros((n, n))

    for i, fund_i in enumerate(fund_names):
        for j, fund_j in enumerate(fund_names):
            matrix[i][j] = jaccard_similarity(fund_holdings_clean[fund_i], fund_holdings_clean[fund_j])
    
    return pd.DataFrame(matrix, index=fund_names, columns=fund_names), fund_names

overlap_df, fund_names = calculate_overlap_matrix()

# ── SIDEBAR SELECTION ──────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🛠️ Portfolio Builder")
    st.markdown("Select mutual funds to analyze their true underlying overlap.")
    selected_funds = st.multiselect(
        "Your Funds:",
        options=fund_names,
        default=["HDFC Top 100", "Mirae Asset Large Cap", "Parag Parikh Flexi Cap"],
        label_visibility="collapsed"
    )

# ── MAIN UI LOGIC ──────────────────────────────────────────────
if len(selected_funds) < 2:
    st.info(" **Welcome!** Please select at least 2 mutual funds from the sidebar to begin your analysis.")
else:
    # Calculations
    assumed_total = sum(len(fund_holdings_clean[f]) for f in selected_funds)
    unique_stocks = set()
    for f in selected_funds:
        unique_stocks.update(fund_holdings_clean[f])
    actual_unique = len(unique_stocks)
    duplicated_positions = assumed_total - actual_unique

    # Metrics Section
    col1, col2, col3 = st.columns(3)
    col1.metric("Funds Selected", len(selected_funds))
    col2.metric("Assumed Positions", assumed_total)
    col3.metric("Actual Unique Stocks", actual_unique, f"-{duplicated_positions} Duplications", delta_color="inverse")

    st.markdown("<br>", unsafe_allow_html=True) # Spacer

    # Charts Section
    chart_col1, spacer, chart_col2 = st.columns([1, 0.05, 1])

    with chart_col1:
        st.markdown("####  Correlation Heatmap")
        st.caption("Darker red indicates severe overlap between fund pairs.")
        
        sub_matrix = overlap_df.loc[selected_funds, selected_funds]
        fig, ax = plt.subplots(figsize=(6, 5))
        
        # Transparent background for the plot
        fig.patch.set_facecolor('none')
        ax.set_facecolor('none')
        
        mask = np.eye(len(selected_funds), dtype=bool)
        sns.heatmap(
            sub_matrix, annot=True, fmt=".1%", cmap="Reds", 
            mask=mask, cbar=False, square=True, ax=ax,
            linewidths=1, linecolor='white'
        )
        plt.xticks(rotation=45, ha="right", fontsize=9, color='#334155')
        plt.yticks(rotation=0, fontsize=9, color='#334155')
        st.pyplot(fig)

    with chart_col2:
        st.markdown("####  Diversification Impact")
        st.caption("Are you buying new companies, or doubling up on existing ones?")
        
        fig2, ax2 = plt.subplots(figsize=(6, 5))
        fig2.patch.set_facecolor('none')
        ax2.set_facecolor('none')
        
        bars = ax2.bar(["Real Diversification\n(Unique)", "Wasted Overlap\n(Duplicated)"], 
                       [actual_unique, duplicated_positions], 
                       color=["#10B981", "#EF4444"], width=0.6)
        
        # Clean up chart borders
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        ax2.spines['left'].set_visible(False)
        ax2.yaxis.set_visible(False)
        ax2.tick_params(axis='x', colors='#334155', labelsize=10)
        
        for bar in bars:
            yval = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2.0, yval + (yval * 0.02), 
                     f"{int(yval)}", ha='center', va='bottom', 
                     fontweight='bold', fontsize=12, color='#0F172A')
        st.pyplot(fig2)