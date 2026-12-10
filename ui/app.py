import streamlit as st
from datetime import date, timedelta
from html import escape
from ui.api_client import generate_travel_plan, download_calendar

st.set_page_config(page_title="Wanderly | Travel Planner", page_icon="✈️",
                   layout="wide", initial_sidebar_state="collapsed")

# ================= HELPERS =================
def render(block: str):
    """Render HTML safely: strips indentation and blank lines, which would
    otherwise make Streamlit's Markdown parser treat the HTML as code."""
    st.markdown("\n".join(l.strip() for l in block.splitlines() if l.strip()),
                unsafe_allow_html=True)

def safe(text: str) -> str:
    """Escape user text before placing it inside HTML."""
    return escape(text.strip()).replace("$", "&#36;").replace("\n", " ")

def stretch(fn, *args, **kwargs):
    """Full-width button that works on old and new Streamlit versions."""
    try:
        return fn(*args, width="stretch", **kwargs)
    except TypeError:
        return fn(*args, use_container_width=True, **kwargs)

def heading(eyebrow, title, description):
    render(f"""<div class="section-eyebrow">{eyebrow}</div>
    <div class="section-title">{title}</div>
    <div class="section-description">{description}</div>""")

def pick_destination(name):
    st.session_state["destination"] = name

# ================= DATA =================
# name, region, tagline, best season, icon, banner gradient
DESTINATIONS = [
    ("Hunza", "Gilgit-Baltistan", "Orchards, forts and Karakoram views.", "Apr – Oct", "🏔️", "linear-gradient(135deg, #17364D, #2F6F86)"),
    ("Skardu", "Gilgit-Baltistan", "Alpine lakes and desert dunes.", "May – Sep", "🏞️", "linear-gradient(135deg, #24566F, #5FA3A8)"),
    ("Swat", "Khyber Pakhtunkhwa", "Green valleys and river towns.", "Apr – Oct", "🌲", "linear-gradient(135deg, #2D6A5E, #7DB9A6)"),
    ("Naran", "Khyber Pakhtunkhwa", "Lake Saif-ul-Malook and mountain meadows.", "Jun – Sep", "⛰️", "linear-gradient(135deg, #31506B, #8FB3C9)"),
]
# Suggested share of the total budget (each row sums to 100)
BUDGET_SPLIT = {
    "Budget":    {"Stay": 30, "Food": 25, "Transport": 28, "Activities": 10, "Buffer": 7},
    "Balanced":  {"Stay": 35, "Food": 22, "Transport": 22, "Activities": 14, "Buffer": 7},
    "Luxury":    {"Stay": 48, "Food": 20, "Transport": 14, "Activities": 12, "Buffer": 6},
    "Adventure": {"Stay": 24, "Food": 18, "Transport": 26, "Activities": 25, "Buffer": 7},
    "Family":    {"Stay": 36, "Food": 24, "Transport": 22, "Activities": 12, "Buffer": 6},
}

INTERESTS = ["Nature and scenery", "Local food", "Culture and history", "Adventure sports",
             "Photography", "Relaxation", "Shopping", "Family activities"]

FEATURES = [
    ("💰", "01 / BUDGET", "Travel cost estimates", "Plan accommodation, food, transport and activities."),
    ("🌤️", "02 / WEATHER", "Weather information", "Check available forecasts for your destination."),
    ("🧭", "03 / DISCOVERY", "Explore destinations", "Discover attractions, restaurants and activities."),
    ("🗓️", "04 / ITINERARY", "Personalized itinerary", "Organize your trip into a practical daily schedule."),
]

STEPS = [
    ("1", "Tell us your plan", "Enter your destination, dates, budget and travel style."),
    ("2", "We organize the details", "Get a budget breakdown and a day-by-day structure."),
    ("3", "Travel with confidence", "Review your plan, adjust it and head out."),
]

TIPS = [
    ("📅", "Check the season", "Mountain roads and weather change a lot between months."),
    ("💼", "Budget for the whole trip", "Include transport to and from the destination, not just the stay."),
    ("✨", "Add your interests", "They help shape a plan that actually feels like yours."),
]

# ================= DESIGN SYSTEM =================
render("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

/* global */
.stApp { background-color: #F5F6F4; color: #243746; color-scheme: light; }
.stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button { font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, sans-serif; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1180px; padding-top: 1.2rem; padding-bottom: 3rem; }
h1, h2, h3, h4, h5 { color: #18364B !important; letter-spacing: -0.3px; font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important; }
div[data-testid="stMarkdownContainer"] p, div[data-testid="stMarkdownContainer"] li { color: #536777; }

/* display font */
.brand, .logo, .hero-title, .hero-card-title, .section-title, .feature-heading, .dest-name, .step-title, .side-title, .result-title, .stat-value, .panel-title, .day-date, .placeholder-title { font-family: 'Plus Jakarta Sans', sans-serif; }

/* nav */
.nav { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; padding: 10px 4px 18px 4px; border-bottom: 1px solid #DCE4E7; }
.nav-left { display: flex; align-items: center; gap: 12px; }
.logo { width: 40px; height: 40px; border-radius: 11px; background: linear-gradient(135deg, #17364D, #2F7A8C); color: #FFF; font-weight: 800; font-size: 1.2rem; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 12px rgba(23, 54, 77, 0.25); }
.brand { font-size: 1.35rem; font-weight: 800; letter-spacing: 2px; color: #18364B; line-height: 1.1; }
.brand-subtitle { font-size: 0.68rem; letter-spacing: 2px; color: #6C8290; margin-top: 2px; }
.nav-right { display: flex; gap: 8px; flex-wrap: wrap; }
.pill { font-size: 0.78rem; font-weight: 600; color: #24566F; background: #E6EFF1; border-radius: 999px; padding: 6px 14px; }
.pill-solid { background: #24566F; color: #FFF; }

/* hero */
.hero { position: relative; overflow: hidden; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 32px; background: linear-gradient(115deg, #17364D, #24566F); border-radius: 18px; padding: 54px 48px; margin: 24px 0 38px 0; box-shadow: 0 14px 34px rgba(23, 54, 77, 0.22); }
.hero::before { content: ""; position: absolute; width: 380px; height: 380px; right: -90px; top: -150px; border-radius: 50%; background: radial-gradient(circle, rgba(169, 210, 213, 0.30), rgba(169, 210, 213, 0) 70%); }
.hero::after { content: ""; position: absolute; width: 300px; height: 300px; left: -100px; bottom: -170px; border-radius: 50%; background: radial-gradient(circle, rgba(255, 255, 255, 0.12), rgba(255, 255, 255, 0) 70%); }
.hero-main, .hero-card { position: relative; z-index: 2; }
.hero-main { flex: 1 1 420px; max-width: 640px; }
.hero-eyebrow, .result-eyebrow { color: #A9D2D5; font-size: 0.78rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; }
.hero-title { color: #FFF; font-size: 2.7rem; line-height: 1.15; font-weight: 800; margin: 14px 0; letter-spacing: -0.8px; }
.hero-description { color: #E1E9ED; font-size: 1.02rem; line-height: 1.7; }
.hero-chips { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 24px; }
.hero-chips span { color: #FFF; font-size: 0.82rem; font-weight: 500; background: rgba(255, 255, 255, 0.12); border: 1px solid rgba(255, 255, 255, 0.18); border-radius: 999px; padding: 7px 14px; }
.hero-card { flex: 0 1 300px; background: rgba(255, 255, 255, 0.10); border: 1px solid rgba(255, 255, 255, 0.20); border-radius: 16px; padding: 22px; backdrop-filter: blur(6px); }
.hero-card-tag { color: #A9D2D5; font-size: 0.68rem; font-weight: 700; letter-spacing: 2px; }
.hero-card-title { color: #FFF; font-size: 1.35rem; font-weight: 800; margin-top: 8px; }
.hero-card-meta { color: #D3E2E6; font-size: 0.84rem; margin: 2px 0 16px 0; }
.mini-row { display: flex; align-items: center; gap: 10px; color: #E1E9ED; font-size: 0.8rem; margin-bottom: 9px; }
.mini-row .mini-label { width: 72px; }
.mini-row .mini-pct { width: 34px; text-align: right; }
.mini-track { flex: 1; height: 7px; background: rgba(255, 255, 255, 0.16); border-radius: 99px; overflow: hidden; }
.mini-track div { height: 100%; background: #A9D2D5; border-radius: 99px; }

/* section headings */
.section-eyebrow { color: #24566F; font-size: 0.74rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; margin-top: 18px; }
.section-title { font-size: 1.6rem; font-weight: 800; color: #18364B; margin: 4px 0 5px 0; letter-spacing: -0.4px; }
.section-description { color: #738491; font-size: 0.93rem; margin-bottom: 20px; }

/* cards */
.feature-card, .dest-card, .step-card, .stat-card, .panel, .day-card { background: #FFF; border: 1px solid #DCE4E7; border-radius: 14px; box-shadow: 0 2px 8px rgba(24, 54, 75, 0.035); }
.feature-card { padding: 22px 20px; min-height: 168px; transition: transform 0.2s ease, box-shadow 0.2s ease; }
.feature-card:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(24, 54, 75, 0.09); }
.feature-icon { width: 44px; height: 44px; border-radius: 12px; background: #E6EFF1; display: flex; align-items: center; justify-content: center; font-size: 1.35rem; margin-bottom: 14px; }
.feature-label { color: #24566F; font-size: 0.7rem; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase; }
.feature-heading { color: #18364B; font-size: 1.04rem; font-weight: 700; margin-top: 6px; }
.feature-description { color: #738491; font-size: 0.84rem; line-height: 1.5; margin-top: 5px; }

/* destinations */
.dest-card { overflow: hidden; margin-bottom: 10px; }
.dest-banner { height: 118px; position: relative; display: flex; align-items: center; justify-content: center; font-size: 2.6rem; }
.dest-region { position: absolute; left: 12px; top: 12px; font-size: 0.68rem; font-weight: 600; color: #FFF; background: rgba(0, 0, 0, 0.25); border-radius: 999px; padding: 4px 10px; }
.dest-body { padding: 16px 18px 18px 18px; }
.dest-name { font-size: 1.12rem; font-weight: 800; color: #18364B; }
.dest-tagline { color: #738491; font-size: 0.84rem; margin-top: 4px; min-height: 38px; }
.dest-season { display: inline-block; margin-top: 10px; font-size: 0.74rem; font-weight: 600; color: #24566F; background: #E6EFF1; border-radius: 6px; padding: 4px 9px; }

/* how it works */
.step-card { padding: 24px 22px; height: 100%; box-shadow: none; }
.step-number { width: 36px; height: 36px; border-radius: 50%; background: #24566F; color: #FFF; font-weight: 700; display: flex; align-items: center; justify-content: center; margin-bottom: 14px; }
.step-title { font-weight: 700; color: #18364B; font-size: 1.02rem; }
.step-text { color: #738491; font-size: 0.86rem; line-height: 1.55; margin-top: 5px; }

/* form */
div[data-testid="stForm"] { background: #FFF; border: 1px solid #D8E1E5; border-radius: 16px; padding: 30px; box-shadow: 0 4px 15px rgba(24, 54, 75, 0.045); }
div[data-testid="stForm"] h4 { font-size: 1.02rem !important; padding: 6px 0 2px 0 !important; }
div[data-testid="stWidgetLabel"] p { color: #304B5C !important; font-weight: 600 !important; font-size: 0.88rem !important; }
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="textarea"] { background-color: #FAFBFC !important; border: 1px solid #CBD7DD !important; border-radius: 9px !important; }
div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea, div[data-baseweb="select"] div, div[data-testid="stDateInput"] input { color: #243746 !important; }
div[data-testid="stDateInput"] input { background-color: #FAFBFC !important; }
div[data-baseweb="input"] input::placeholder, div[data-baseweb="textarea"] textarea::placeholder { color: #8A9AA5 !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"]:focus-within, div[data-baseweb="textarea"]:focus-within { border-color: #24566F !important; }
span[data-baseweb="tag"] { background-color: #E3F0F1 !important; border-radius: 999px !important; }
span[data-baseweb="tag"] span { color: #18364B !important; }
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li, div[data-baseweb="calendar"], div[data-baseweb="calendar"] div { background-color: #FFF; color: #243746; }
div[data-testid="stNumberInput"] button { background-color: #FAFBFC !important; color: #243746 !important; }

/* side panel */
.side-card { background: linear-gradient(160deg, #17364D, #24566F); border-radius: 16px; padding: 28px 24px; color: #FFF; box-shadow: 0 10px 26px rgba(23, 54, 77, 0.18); }
.side-title { font-size: 1.15rem; font-weight: 800; margin-bottom: 4px; }
.side-sub { color: #C9DCE1; font-size: 0.84rem; margin-bottom: 18px; }
.side-item { display: flex; gap: 12px; margin-bottom: 16px; }
.side-icon { flex: 0 0 34px; height: 34px; border-radius: 10px; background: rgba(255, 255, 255, 0.14); display: flex; align-items: center; justify-content: center; }
.side-item-title { font-weight: 600; font-size: 0.9rem; color: #FFF; }
.side-item-text { color: #C9DCE1; font-size: 0.8rem; line-height: 1.45; margin-top: 2px; }

/* buttons */
div[data-testid="stFormSubmitButton"] button { background: linear-gradient(135deg, #24566F, #2F7A8C) !important; border: none !important; border-radius: 10px !important; padding: 0.75rem 1.2rem !important; box-shadow: 0 6px 16px rgba(36, 86, 111, 0.28); transition: transform 0.15s ease, box-shadow 0.15s ease; }
div[data-testid="stFormSubmitButton"] button:hover { transform: translateY(-1px); box-shadow: 0 10px 22px rgba(36, 86, 111, 0.34); }
div[data-testid="stFormSubmitButton"] button p, div[data-testid="stFormSubmitButton"] button span { color: #FFF !important; font-weight: 700 !important; }
div[data-testid="stButton"] button { background-color: #FFF !important; border: 1px solid #CBD7DD !important; border-radius: 9px !important; }
div[data-testid="stButton"] button p { color: #24566F !important; font-weight: 600 !important; font-size: 0.85rem !important; }
div[data-testid="stButton"] button:hover { background-color: #E6EFF1 !important; border-color: #24566F !important; }

/* results */
.result-banner { background: linear-gradient(115deg, #17364D, #24566F); border-radius: 16px; padding: 30px 32px; margin: 28px 0 18px 0; }
.result-eyebrow { font-size: 0.74rem; }
.result-title { color: #FFF; font-size: 2rem; font-weight: 800; margin-top: 6px; }
.result-sub { color: #D3E2E6; font-size: 0.92rem; margin-top: 4px; }
.stat-card { padding: 18px 20px; }
.stat-label { color: #738491; font-size: 0.72rem; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; }
.stat-value { color: #18364B; font-size: 1.35rem; font-weight: 800; margin-top: 6px; }
.panel { padding: 24px; height: 100%; }
.panel-title { font-weight: 800; font-size: 1.08rem; color: #18364B; }
.panel-note { color: #8A9AA5; font-size: 0.78rem; margin: 3px 0 18px 0; }
.bar-head { display: flex; justify-content: space-between; font-size: 0.86rem; color: #304B5C; font-weight: 600; margin-bottom: 6px; }
.bar-head .bar-amount { color: #738491; font-weight: 500; }
.bar-track { height: 9px; background: #E6EFF1; border-radius: 99px; overflow: hidden; margin-bottom: 16px; }
.bar-fill { height: 100%; background: linear-gradient(90deg, #24566F, #5FA3A8); border-radius: 99px; }
.detail-row { display: flex; justify-content: space-between; padding: 11px 0; border-bottom: 1px solid #EDF1F3; font-size: 0.88rem; color: #536777; }
.detail-row strong { color: #18364B; }
.chip-wrap { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.chip { font-size: 0.78rem; font-weight: 600; color: #24566F; background: #E6EFF1; border-radius: 999px; padding: 6px 12px; }
.note-box { margin-top: 14px; padding: 12px 14px; background: #F5F6F4; border-left: 3px solid #24566F; border-radius: 6px; color: #536777; font-size: 0.84rem; }

/* tabs */
button[data-baseweb="tab"] p { color: #738491 !important; font-weight: 600 !important; }
button[data-baseweb="tab"][aria-selected="true"] p { color: #18364B !important; }
div[data-baseweb="tab-highlight"] { background-color: #24566F !important; }

/* itinerary */
.day-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 14px; margin-top: 8px; }
.day-card { padding: 18px; box-shadow: none; }
.day-label { color: #24566F; font-size: 0.72rem; font-weight: 700; letter-spacing: 1.5px; }
.day-date { font-weight: 800; color: #18364B; font-size: 1.02rem; margin: 3px 0 12px 0; }
.slot { display: flex; gap: 10px; padding: 9px 0; border-top: 1px solid #EDF1F3; font-size: 0.82rem; }
.slot-time { flex: 0 0 76px; font-weight: 600; color: #304B5C; }
.slot-text { color: #8A9AA5; }
.placeholder { background: #FFF; border: 1px dashed #CBD7DD; border-radius: 14px; padding: 34px 24px; text-align: center; margin-top: 8px; }
.placeholder-icon { font-size: 2rem; }
.placeholder-title { font-weight: 700; color: #18364B; margin-top: 8px; }
.placeholder-text { color: #738491; font-size: 0.86rem; margin-top: 4px; }

/* alerts, expander, footer */
div[data-testid="stAlert"] p { color: #243746 !important; }
div[data-testid="stExpander"] { background: #FFF; border: 1px solid #DCE4E7 !important; border-radius: 12px; }
div[data-testid="stExpander"] summary p { color: #18364B !important; font-weight: 600; }
.footer { border-top: 1px solid #DCE4E7; margin-top: 50px; padding-top: 20px; text-align: center; color: #7B8B96; font-size: 0.82rem; }
.footer strong { color: #18364B; letter-spacing: 2px; }

/* mobile */
@media (max-width: 768px) {
  .hero { padding: 34px 22px; }
  .hero-title { font-size: 1.95rem; }
  div[data-testid="stForm"] { padding: 18px; }
}
</style>
""")


# ================= NAV =================
pills = "".join(f'<span class="pill">{p}</span>' for p in ("Budget", "Weather", "Discovery"))

render(f"""
<div class="nav">
    <div class="nav-left">
        <div class="logo">W</div>
        <div>
            <div class="brand">WANDERLY</div>
            <div class="brand-subtitle">TRAVEL PLANNING, REIMAGINED</div>
        </div>
    </div>
    <div class="nav-right">{pills}<span class="pill pill-solid">AI Planner</span></div>
</div>
""")

# ================= HERO =================
mini_rows = "".join(
    f'<div class="mini-row"><span class="mini-label">{name}</span>'
    f'<div class="mini-track"><div style="width:{pct}%"></div></div>'
    f'<span class="mini-pct">{pct}%</span></div>'
    for name, pct in list(BUDGET_SPLIT["Balanced"].items())[:4]
)

render(f"""
<div class="hero">
    <div class="hero-main">
        <div class="hero-eyebrow">DISCOVER &nbsp; • &nbsp; PLAN &nbsp; • &nbsp; EXPERIENCE</div>
        <div class="hero-title">Every journey deserves<br>a thoughtful plan.</div>
        <div class="hero-description">
            Plan your next trip with intelligent budget estimates,
            destination discovery, available weather forecasts and
            personalized day-by-day itineraries.
        </div>
        <div class="hero-chips">
            <span>💰 Budgets in PKR</span><span>🌤️ Weather outlook</span><span>🗺️ Daily itineraries</span>
        </div>
    </div>
    <div class="hero-card">
        <div class="hero-card-tag">SAMPLE PLAN</div>
        <div class="hero-card-title">Hunza Valley</div>
        <div class="hero-card-meta">3 days &nbsp;•&nbsp; Balanced style</div>
        {mini_rows}
    </div>
</div>
""")

# ================= FEATURES =================
heading("WHAT YOU GET", "Everything you need to plan", "One place for your essential travel planning needs.")

for col, (icon, label, title, text) in zip(st.columns(4), FEATURES):
    with col:
        render(f"""<div class="feature-card">
            <div class="feature-icon">{icon}</div>
            <div class="feature-label">{label}</div>
            <div class="feature-heading">{title}</div>
            <div class="feature-description">{text}</div>
        </div>""")

# ================= POPULAR DESTINATIONS =================
st.write("")
heading("INSPIRATION", "Popular destinations", "Not sure where to go? Pick one and we'll fill in the form for you.")

for col, (name, region, tagline, season, icon, gradient) in zip(st.columns(4), DESTINATIONS):
    with col:
        render(f"""<div class="dest-card">
            <div class="dest-banner" style="background: {gradient};">
                <span class="dest-region">{region}</span>{icon}
            </div>
            <div class="dest-body">
                <div class="dest-name">{name}</div>
                <div class="dest-tagline">{tagline}</div>
                <span class="dest-season">Best: {season}</span>
            </div>
        </div>""")
        stretch(st.button, f"Plan {name}", key=f"pick_{name}",
                on_click=pick_destination, args=(name,))

# ================= HOW IT WORKS =================
st.write("")
heading("SIMPLE PROCESS", "How it works", "From idea to itinerary in three steps.")

for col, (num, title, text) in zip(st.columns(3), STEPS):
    with col:
        render(f"""<div class="step-card">
            <div class="step-number">{num}</div>
            <div class="step-title">{title}</div>
            <div class="step-text">{text}</div>
        </div>""")

# ================= TRAVEL PLANNING FORM =================
st.write("")
st.write("")
heading("GET STARTED", "Plan your journey", "Share a few details and let Wanderly help organize your trip.")

form_col, side_col = st.columns([1.8, 1], gap="large")

with form_col:
    with st.form("travel_planning_form"):

        st.markdown("#### Destination")
        destination = st.text_input(
            "Where would you like to go?", key="destination",
            placeholder="Enter a city or country, e.g. Hunza, Skardu or Paris")

        st.markdown("#### Travel dates")
        d1, d2 = st.columns(2)
        start_date = d1.date_input("Departure date", value=date.today() + timedelta(days=7), min_value=date.today())
        end_date = d2.date_input("Return date", value=date.today() + timedelta(days=9), min_value=date.today())

        st.markdown("#### Budget and travel preferences")
        b1, b2 = st.columns(2)
        budget = b1.number_input("Total travel budget (PKR)", min_value=1000, value=100000, step=5000)
        travelers = b2.number_input("Number of travelers", min_value=1, max_value=30, value=2, step=1)
        travel_style = st.selectbox("Preferred travel style", list(BUDGET_SPLIT))
        interests = st.multiselect("Interests (optional)", INTERESTS, placeholder="Choose what you enjoy")

        st.markdown("#### Additional preferences")
        additional_requirements = st.text_area(
            "What would make this trip special?", height=100,
            placeholder=("For example: local food, scenic locations, "
                         "family-friendly activities or affordable experiences."))

        submitted = stretch(st.form_submit_button, "Create my travel plan")

with side_col:
    tips = "".join(
        f"""<div class="side-item"><div class="side-icon">{icon}</div><div>
        <div class="side-item-title">{title}</div><div class="side-item-text">{text}</div></div></div>"""
        for icon, title, text in TIPS)
    render(f"""<div class="side-card">
        <div class="side-title">Planning tips</div>
        <div class="side-sub">Small details make a big difference.</div>
        {tips}
    </div>""")


# VALIDATION AND RESULTS
if submitted:
    if not destination.strip():
        st.error("Please enter a destination.")
    elif end_date < start_date:
        st.error("Return date cannot be earlier than departure date.")
    else:
        trip_days = (end_date - start_date).days + 1
        dest_name = safe(destination)

        # Send the form details to the FastAPI backend.
        try:
            with st.spinner(
                "Wanderly is preparing your travel plan. "
                "This may take a little while..."
            ):
                result = generate_travel_plan(
                    destination=destination.strip(),
                    budget=float(budget),
                    days=trip_days,
                    start_date=start_date.isoformat(),
                    end_date=end_date.isoformat(),
                    travel_style=travel_style,
                    travelers=travelers,
                    interests=interests,
                    additional_requirements=additional_requirements
                )

        except Exception as error:
            st.error(str(error))
            st.stop()

        # Display the generated trip heading.
        render(f"""
        <div class="result-banner">
            <div class="result-eyebrow">YOUR TRIP</div>
            <div class="result-title">{dest_name}</div>
            <div class="result-sub">
                {start_date:%d %b %Y} &nbsp;→&nbsp;
                {end_date:%d %b %Y} &nbsp;•&nbsp; {trip_days} days
            </div>
        </div>
        """)

        # Display trip summary statistics.
        stats = [
            ("Duration", f"{trip_days} days"),
            ("Travelers", f"{travelers}"),
            ("Total budget", f"PKR {budget:,.0f}"),
            (
                "Per person / day",
                f"PKR {budget / travelers / trip_days:,.0f}"
            ),
        ]

        for column, (label, value) in zip(st.columns(4), stats):
            with column:
                render(f"""
                <div class="stat-card">
                    <div class="stat-label">{label}</div>
                    <div class="stat-value">{value}</div>
                </div>
                """)

        st.write("")

        # Show any warnings returned by the backend.
        for warning in result.get("warnings", []):
            st.warning(warning)

        # Organize the actual backend results into tabs.
        tab_budget, tab_itinerary, tab_weather, tab_discover = st.tabs(
            ["💰 Budget", "🗓️ Itinerary", "🌤️ Weather", "📍 Discover"]
        )

        with tab_budget:
            st.markdown("### AI-generated budget estimate")
            st.caption(
                "These are AI-generated estimates, not verified live prices."
            )
            st.markdown(result.get(
                "budget_breakdown",
                "Budget information is unavailable."
            ))

        
        with tab_itinerary:
            st.markdown("### Your day-by-day itinerary")

            itinerary = result.get("structured_itinerary", {})
            itinerary_days = itinerary.get("days", [])

            if not itinerary_days:
                st.info("No itinerary days were returned.")

            for day in itinerary_days:
                day_number = day.get("day", "")
                day_date = day.get("date", "")

                with st.expander(
                    f"Day {day_number} — {day_date}",
                    expanded=True
                ):
                    for activity in day.get("activities", []):
                        st.markdown(
                            f"**{activity.get('time', 'Activity')} — "
                            f"{activity.get('activity', '')}**"
                        )

                        st.write(
                            f"**Location:** {activity.get('location', '')}"
                        )

                        st.write(activity.get("description", ""))
                        st.divider()

                    food = day.get("food_recommendations", [])

                    if food:
                        st.markdown("**Food recommendations**")

                        for item in food:
                            st.write(f"- {item}")

                    transportation = day.get("transportation", "")

                    if transportation:
                        st.markdown("**Transportation**")
                        st.write(transportation)

                    tips = day.get("travel_tips", [])

                    if tips:
                        st.markdown("**Travel tips**")

                        for tip in tips:
                            st.write(f"- {tip}")

            # Calendar download
            if itinerary_days:
                st.divider()
                st.markdown("### Save your itinerary")

                try:
                    calendar_data = download_calendar(itinerary)

                    safe_destination = "".join(
                        character if character.isalnum() or character in "-_"
                        else "_"
                        for character in itinerary.get(
                            "destination",
                            "trip"
                        )
                    )

                    st.download_button(
                        label="Download itinerary calendar (.ics)",
                        data=calendar_data,
                        file_name=f"wanderly_{safe_destination}.ics",
                        mime="text/calendar",
                        key="download_itinerary_calendar"
                    )

                    st.caption(
                        "Add your travel activities to a calendar "
                        "application that supports ICS files."
                    )

                except Exception as error:
                    st.error(
                        f"Could not prepare the calendar file: {error}"
                    )

       
        with tab_weather:
            st.markdown("### Destination weather")

            weather_data = result.get("weather", {})
            daily = weather_data.get("daily", {})
            current = weather_data.get("current", {})

            # Weather code descriptions from Open-Meteo (WMO codes)
            weather_conditions = {
                0: "Clear sky",
                1: "Mainly clear",
                2: "Partly cloudy",
                3: "Overcast",
                45: "Fog",
                48: "Depositing rime fog",
                51: "Light drizzle",
                53: "Moderate drizzle",
                55: "Dense drizzle",
                61: "Light rain",
                63: "Moderate rain",
                65: "Heavy rain",
                71: "Light snowfall",
                73: "Moderate snowfall",
                75: "Heavy snowfall",
                77: "Snow grains",
                80: "Rain showers",
                81: "Moderate rain showers",
                82: "Heavy rain showers",
                85: "Snow showers",
                86: "Heavy snow showers",
                95: "Thunderstorm",
                96: "Thunderstorm with hail",
                99: "Thunderstorm with heavy hail"
            }

            def describe_weather(code):
                try:
                    return weather_conditions.get(
                        int(code),
                        "Condition unavailable"
                    )
                except (TypeError, ValueError):
                    return "Condition unavailable"

            # Show the forecast availability message without raw JSON
            weather_information = result.get(
                "weather_information",
                "Weather information is unavailable."
            )

            weather_notice = weather_information.split("\n")[0]

            if daily.get("time"):
                st.success(weather_notice)
            else:
                st.info(weather_notice)

            # Current weather
            if current:
                st.markdown("#### Current conditions")

                current_code = current.get("weather_code")
                current_temp = current.get("temperature_2m")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Temperature",
                        f"{current_temp}°C"
                        if current_temp is not None else "N/A"
                    )

                with col2:
                    st.metric(
                        "Conditions",
                        describe_weather(current_code)
                    )

                with col3:
                    humidity = current.get("relative_humidity_2m")
                    st.metric(
                        "Humidity",
                        f"{humidity}%"
                        if humidity is not None else "N/A"
                    )

                st.divider()

            # Daily forecast
            forecast_dates = daily.get("time", [])

            if forecast_dates:
                st.markdown("#### Daily forecast")

                for index, forecast_date in enumerate(forecast_dates):
                    weather_code = daily.get("weather_code", [])
                    max_temps = daily.get("temperature_2m_max", [])
                    min_temps = daily.get("temperature_2m_min", [])
                    rain_chances = daily.get(
                        "precipitation_probability_max", []
                    )

                    code = (
                        weather_code[index]
                        if index < len(weather_code) else None
                    )

                    maximum = (
                        max_temps[index]
                        if index < len(max_temps) else None
                    )

                    minimum = (
                        min_temps[index]
                        if index < len(min_temps) else None
                    )

                    rain = (
                        rain_chances[index]
                        if index < len(rain_chances) else None
                    )

                    with st.container(border=True):
                        st.markdown(f"**{forecast_date}**")
                        st.write(describe_weather(code))

                        col1, col2, col3 = st.columns(3)

                        with col1:
                            st.metric(
                                "High",
                                f"{maximum}°C"
                                if maximum is not None else "N/A"
                            )

                        with col2:
                            st.metric(
                                "Low",
                                f"{minimum}°C"
                                if minimum is not None else "N/A"
                            )

                        with col3:
                            st.metric(
                                "Rain chance",
                                f"{rain}%"
                                if rain is not None else "N/A"
                            )

            else:
                st.warning(
                    "A daily forecast is not available for your "
                    "selected travel dates."
                )

        with tab_discover:
            st.markdown("### Places to explore")

            places = result.get("places", [])

            if not places:
                st.info("No search results are currently available.")

            for place in places:
                title = place.get("title", "Destination suggestion")
                description = place.get("description", "")
                url = place.get("url", "")

                st.markdown(f"**{title}**")

                if description:
                    st.write(description)

                if url:
                    st.markdown(f"[Visit website]({url})")

                st.divider()

        # Keep the submitted request available for inspection.
        payload = {
            "destination": destination.strip(),
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "trip_days": trip_days,
            "budget_pkr": budget,
            "travelers": travelers,
            "travel_style": travel_style,
            "interests": interests,
            "additional_requirements": additional_requirements.strip(),
        }

        with st.expander("View submitted request"):
            st.json(payload)

# ================= FOOTER =================
render("""<div class="footer"><strong>WANDERLY</strong> &nbsp;|&nbsp; Thoughtful planning. Better journeys.</div>""")