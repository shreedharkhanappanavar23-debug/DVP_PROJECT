# Importing libraries
import streamlit as st
import pickle
import pandas as pd
import base64

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="IPL Win Predictor",
    page_icon="🏏",
    layout="wide"
)

# ---------------- BACKGROUND IMAGE FUNCTION ----------------
def add_bg_from_local(image_file):
    with open(image_file, "rb") as image:
        encoded_string = base64.b64encode(image.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: linear-gradient(rgba(0,0,0,0.75), rgba(0,0,0,0.75)),
                        url("data:image/png;base64,{encoded_string}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}

        /* Main title */
        .main-title {{
            text-align: center;
            font-size: 55px;
            font-weight: bold;
            color: #FFD700;
            margin-bottom: 10px;
        }}

        /* Subtitle */
        .sub-title {{
            text-align: center;
            color: white;
            font-size: 20px;
            margin-bottom: 40px;
        }}

        /* Glassmorphism card */
        .card {{
            background: rgba(255, 255, 255, 0.12);
            padding: 25px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
            box-shadow: 0px 8px 32px rgba(0,0,0,0.3);
        }}

        /* Streamlit labels */
        label {{
            color: white !important;
            font-size: 17px !important;
            font-weight: 600 !important;
        }}

        /* Button Styling */
        div.stButton > button:first-child {{
            background: linear-gradient(90deg, #ff512f, #dd2476);
            color: white;
            border-radius: 12px;
            height: 3.2em;
            width: 100%;
            font-size: 18px;
            font-weight: bold;
            border: none;
            transition: 0.3s;
        }}

        div.stButton > button:first-child:hover {{
            transform: scale(1.03);
            background: linear-gradient(90deg, #fc466b, #3f5efb);
        }}

        /* Result Box */
        .result-box {{
            text-align: center;
            background: rgba(255,255,255,0.15);
            padding: 20px;
            border-radius: 15px;
            margin-top: 25px;
            color: white;
            font-size: 28px;
            font-weight: bold;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# Add your background image here
add_bg_from_local('ipl.jpg')   # Put image in same folder

# ---------------- TEAMS ----------------
teams = [
    'Sunrisers Hyderabad',
    'Mumbai Indians',
    'Royal Challengers Bangalore',
    'Kolkata Knight Riders',
    'Kings XI Punjab',
    'Chennai Super Kings',
    'Rajasthan Royals',
    'Delhi Capitals',
    'Lucknow Super Giants',
    'Gujarat Titans'
]

# ---------------- CITIES ----------------
cities = [
    'Hyderabad', 'Bangalore', 'Mumbai', 'Indore', 'Kolkata', 'Delhi',
    'Chandigarh', 'Jaipur', 'Chennai', 'Cape Town', 'Port Elizabeth',
    'Centurion', 'Johannesburg', 'Kimberley',
    'Bloemfontein', 'Ahmedabad', 'Cuttack', 'Nagpur',
    'Dharamsala', 'Visakhapatnam', 'Pune'
]

# ---------------- LOAD MODEL ----------------
pipe = pickle.load(open('pipe.pkl', 'rb'))

# ---------------- HEADER ----------------
st.markdown("<div class='main-title'>🏏 IPL WIN PREDICTOR</div>", unsafe_allow_html=True)

st.markdown(
    "<div class='sub-title'>Predict Live Match Winning Probability using Machine Learning</div>",
    unsafe_allow_html=True
)

# ---------------- MAIN CARD ----------------
with st.container():
    st.markdown("<div class='card'>", unsafe_allow_html=True)

    # Team Selection
    col1, col2 = st.columns(2)

    with col1:
        batting_team = st.selectbox(
            '🏏 Select Batting Team',
            sorted(teams)
        )

    with col2:
        bowling_team = st.selectbox(
            '🎯 Select Bowling Team',
            sorted(teams)
        )

    # City
    selected_city = st.selectbox(
        '📍 Select Host City',
        sorted(cities)
    )

    # Target
    target = st.number_input(
        '🎯 Target Score',
        min_value=1,
        step=1
    )

    # Match Details
    col3, col4, col5 = st.columns(3)

    with col3:
        score = st.number_input(
            '🏃 Current Score',
            min_value=0,
            step=1
        )

    with col4:
        overs = st.number_input(
            '⏱ Overs Completed',
            min_value=0.1,
            max_value=20.0,
            step=0.1
        )

    with col5:
        wickets = st.number_input(
            '❌ Wickets Out',
            min_value=0,
            max_value=10,
            step=1
        )

    # ---------------- PREDICTION ----------------
    if st.button('🚀 Predict Winning Probability'):

        # Prevent same team selection
        if batting_team == bowling_team:
            st.error("Batting and Bowling teams cannot be the same!")
        else:

            runs_left = target - score
            balls_left = 120 - (overs * 6)
            wickets_remaining = 10 - wickets

            # Avoid division by zero
            if overs > 0 and balls_left > 0:

                crr = score / overs
                rrr = (runs_left * 6) / balls_left

                input_df = pd.DataFrame({
                    'batting_team': [batting_team],
                    'bowling_team': [bowling_team],
                    'city': [selected_city],
                    'runs_left': [runs_left],
                    'balls_left': [balls_left],
                    'wickets': [wickets_remaining],
                    'total_runs_x': [target],
                    'crr': [crr],
                    'rrr': [rrr]
                })

                result = pipe.predict_proba(input_df)

                loss = result[0][0]
                win = result[0][1]

                # ---------------- RESULTS ----------------
                st.markdown(
                    f"""
                    <div class='result-box'>
                        🏆 {batting_team}: {round(win * 100)}% Win Probability
                        <br><br>
                        ⚡ {bowling_team}: {round(loss * 100)}% Win Probability
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            else:
                st.error("Overs and balls left must be greater than zero.")

    st.markdown("</div>", unsafe_allow_html=True)