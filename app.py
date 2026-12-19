import streamlit as st

# --------------------------------------------------
# Application configuration
# --------------------------------------------------

st.set_page_config(
    page_title="HepatoGuard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# Custom sidebar styling
# --------------------------------------------------

st.markdown("""
<style>

    /* Sidebar brand title */
    [data-testid="stSidebar"] h1 {
        font-size: 32px !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }

    /* Navigation menu labels */
    [data-testid="stSidebar"] [data-testid="stPageLink"] p {
        font-size: 19px !important;
        font-weight: 500 !important;
    }

    /* Navigation menu spacing */
    [data-testid="stSidebar"] [data-testid="stPageLink"] a {
        min-height: 48px;
        padding: 10px 12px !important;
        border-radius: 8px;
    }

    /* Navigation icons */
    [data-testid="stSidebar"] [data-testid="stPageLink"] svg {
        width: 23px !important;
        height: 23px !important;
    }

    [data-testid="stSidebar"] [data-testid="stIconMaterial"] {
        font-size: 23px !important;
    }

    /* Sidebar captions */
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        font-size: 15px !important;
        line-height: 1.5;
    }
     /* HepatoGuard brand container */
.hg-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
}

/* Medical shield symbol */
.hg-shield {
    width: 48px;
    height: 54px;
    flex-shrink: 0;
    background: #06B6D4;
    clip-path: polygon(
        50% 0%, 95% 16%, 95% 55%,
        80% 78%, 50% 100%, 20% 78%,
        5% 55%, 5% 16%
    );
    display: flex;
    align-items: center;
    justify-content: center;
    color: #172554;
    font-size: 38px;
    font-weight: 700;
    line-height: 1;
}

/* Brand name */
.hg-brand-name {
    font-size: 30px;
    font-weight: 750;
    color: #FFFFFF;
    letter-spacing: -0.8px;
    line-height: 1.2;
}

/* Guard accent color */
.hg-brand-name span {
    color: #06B6D4;
}

/* Brand subtitle */
.hg-brand-subtitle {
    font-size: 13px;
    color: #B7C6E4;
    letter-spacing: 0.3px;
    margin-top: 4px;
}

/* Navigation icon color */
[data-testid="stSidebar"] [data-testid="stPageLink"] [data-testid="stIconMaterial"],
[data-testid="stSidebar"] [data-testid="stPageLink"] svg {
    color: #06B6D4 !important;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Define application pages
# --------------------------------------------------

home_page = st.Page(
    "pages/home.py",
    title="Home",
    icon=":material/home:",
    default=True
)

assessment_page = st.Page(
    "pages/risk_assessment.py",
    title="Risk Assessment",
    icon=":material/assignment:"
)

results_page = st.Page(
    "pages/results.py",
    title="Results",
    icon=":material/description:"
)

performance_page = st.Page(
    "pages/model_performance.py",
    title="Model Performance",
    icon=":material/monitoring:"
)

about_page = st.Page(
    "pages/about.py",
    title="About",
    icon=":material/info:"
)

# --------------------------------------------------
# Application navigation
# --------------------------------------------------

pages = [
    home_page,
    assessment_page,
    results_page,
    performance_page,
    about_page
]

navigation = st.navigation(pages, position="hidden")

# --------------------------------------------------
# Sidebar layout
# --------------------------------------------------

with st.sidebar:
    # HepatoGuard brand identity
    st.markdown("""
<div class="hg-brand">
    <div class="hg-shield" aria-hidden="true">+</div>
    <div>
        <div class="hg-brand-name">Hepato<span>Guard</span></div>
        <div class="hg-brand-subtitle">Liver Fibrosis Screening</div>
    </div>
</div>
""", unsafe_allow_html=True)

    st.divider()

    for page in pages:
        st.page_link(page, width="stretch")

    st.divider()

    st.caption("Research & Educational Prototype")
    st.caption("Version 1.0")

# --------------------------------------------------
# Run selected page
# --------------------------------------------------

navigation.run()