import streamlit as st
from db import insert_user, get_leaderboard
import datetime

st.set_page_config(page_title="🎉 Happy Birthday Rituraj!", layout="centered")

# Initialize session state
if "page" not in st.session_state:
    st.session_state.page = "intro"
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False

# 🎂 Birthday date
birthday_date = datetime.date(datetime.datetime.now().year, 9, 5)
today = datetime.date.today()
days_difference = (birthday_date - today).days

# ✅ Correct answers (for scoring)
correct_answers = {
    "ans1": "Rituraj",
    "ans2": "Writing stories or poems",
    "ans3": "Rajma chawal",
    "ans4": "High School",
    "ans5": "Step back and reflect"
}

# 🎉 INTRO PAGE
if st.session_state.page == "intro":
    if days_difference > 0:
        countdown_html = f'<h2 style="color:#FFD700;">⏳ Countdown: {days_difference} days to go!</h2>'
    else:
        countdown_html = '<h2 style="color:#FFD700;">🎉 Bhai ka Happy Birthday!</h2>'

    st.markdown(
        f"""
        <div style="text-align: center; padding: 20px;">
            <h1 style="color:#FF69B4;">🎂 Happy Birthday Rituraj 🎂</h1>
            <h3 style="color:#9370DB;">Wishing you love, laughter, and joy today 💜</h3>
            {countdown_html}
            <img src="https://media.tenor.com/2roX3uxz_68AAAAC/birthday-cake.gif" width="300">
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("Next ➡️", key="intro_next"):
        st.session_state.page = "quiz"
        st.rerun()  # 🔑 force rerun immediately so only 1 click is needed

# 📝 QUIZ PAGE
elif st.session_state.page == "quiz":
    st.header("✨ Celebrate RituRaj by answering fun MCQs below!")

    with st.form("bday_form", clear_on_submit=False):
        name = st.text_input("Your Name")
        nickname = st.text_input("Nickname")
        unique_id = st.text_input("Phone")

        ans1 = st.radio("Q1: What’s my nickname at home?", ["Raj", "Ritu", "Rituraj"])
        ans2 = st.radio("Q2: When I’m feeling low, what’s my go-to way to recharge my soul?", 
                        ["Writing stories or poems", "Stepping outside for fresh air", "Eating and sleeping in"])
        ans3 = st.radio("Q3: What’s my comfort food—the dish that feels like home?", 
                        ["Curd rice", "Sweets and pastries", "Rajma chawal"])
        ans4 = st.radio("Q4: If I could relive one stage of my life, which would I choose?", 
                        ["Childhood", "High School", "College"])
        ans5 = st.radio("Q5: When faced with emotional conflict, what’s my natural instinct?", 
                        ["Confront head-on", "Step back and reflect", "Seek distractions"])
        ans6 = st.text_input("Bonus Q6 (not scored): Write the Bollywood character you think I relate to emotionally & spiritually")

        submitted = st.form_submit_button("Submit 🎈")
        if submitted:
            if unique_id and name and nickname and ans6.strip():
                # ✅ Calculate score
                score = sum([
                    ans1 == correct_answers["ans1"],
                    ans2 == correct_answers["ans2"],
                    ans3 == correct_answers["ans3"],
                    ans4 == correct_answers["ans4"],
                    ans5 == correct_answers["ans5"]
                ])

                # ✅ Insert into SQL before any navigation
                insert_user(unique_id, name, nickname, ans1, ans2, ans3, ans4, ans5, ans6, score)
                st.success(f"🎉 Your response has been saved! You scored {score}/5 💜")
                st.session_state.quiz_submitted = True
            else:
                st.error("⚠️ Please fill all required fields (Name, Nickname, Phone, and Bonus Q6).")

    # 🚦 Show Next button ONLY after successful submission
    if st.session_state.quiz_submitted:
        if st.button("Next ➡️", key="quiz_next"):
            st.session_state.page = "leaderboard"
            st.rerun()  # 🔑 force rerun immediately

# 🏆 LEADERBOARD PAGE
elif st.session_state.page == "leaderboard":
    st.header("🏆 RituRaj Birthday Quiz Leaderboard")

    leaderboard = get_leaderboard()

    if not leaderboard.empty:
        leaderboard.reset_index(drop=True, inplace=True)
        for i, row in leaderboard.iterrows():
            rank = i + 1
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
            st.markdown(
                f"""
                <div style="background:#222;padding:15px;margin:10px;border-radius:10px;
                color:white;font-size:18px;">
                    {medal} <b>{row['name']} ({row['nickname']})</b> — {row['score']} points
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        st.info("No entries yet. Be the first to wish 🎉")
