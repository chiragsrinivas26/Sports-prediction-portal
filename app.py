import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import hashlib
import os

# Page config
st.set_page_config(
    page_title="Sports Prediction Portal",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Constants
ADMIN_EMAIL = "chirag.srinivas@plivo.com"
DB_PATH = os.path.join(os.path.dirname(__file__), "predictions.db")

# Custom CSS
st.markdown("""
<style>
    /* Main container */
    .main .block-container {
        padding-top: 2rem;
        max-width: 1200px;
    }

    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }

    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }

    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.9;
    }

    /* Card styling */
    .card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin-bottom: 1rem;
        border: 1px solid #e2e8f0;
    }

    .card:hover {
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        transform: translateY(-2px);
        transition: all 0.2s ease;
    }

    /* Tournament card */
    .tournament-card {
        background: white;
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #6366f1;
        margin-bottom: 1rem;
    }

    .tournament-card.active {
        border-left-color: #10b981;
    }

    .tournament-card.upcoming {
        border-left-color: #f59e0b;
    }

    /* Fixture card */
    .fixture-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        margin-bottom: 1rem;
        border: 1px solid #e2e8f0;
    }

    .fixture-card.correct {
        border-left: 4px solid #10b981;
        background: #f0fdf4;
    }

    .fixture-card.incorrect {
        border-left: 4px solid #ef4444;
        background: #fef2f2;
    }

    /* Team display */
    .team-vs {
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 1rem;
        padding: 1rem;
        font-size: 1.2rem;
        font-weight: 600;
    }

    .team-name {
        background: #f1f5f9;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        min-width: 120px;
        text-align: center;
    }

    .team-name.winner {
        background: #d1fae5;
        color: #065f46;
    }

    .vs-badge {
        background: #6366f1;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 50%;
        font-weight: 700;
    }

    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
    }

    .status-active {
        background: #d1fae5;
        color: #065f46;
    }

    .status-upcoming {
        background: #fef3c7;
        color: #92400e;
    }

    .status-completed {
        background: #e2e8f0;
        color: #475569;
    }

    /* Prediction buttons */
    .prediction-btn {
        background: white;
        border: 2px solid #e2e8f0;
        padding: 1rem 2rem;
        border-radius: 12px;
        cursor: pointer;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .prediction-btn:hover {
        border-color: #6366f1;
        background: #f5f3ff;
    }

    .prediction-btn.selected {
        border-color: #6366f1;
        background: #6366f1;
        color: white;
    }

    /* Stats display */
    .stat-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }

    .stat-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: #1e293b;
    }

    .stat-label {
        color: #64748b;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .stat-correct .stat-value { color: #10b981; }
    .stat-incorrect .stat-value { color: #ef4444; }
    .stat-pending .stat-value { color: #f59e0b; }

    /* Leaderboard */
    .leaderboard-row {
        display: flex;
        align-items: center;
        padding: 1rem;
        border-bottom: 1px solid #e2e8f0;
    }

    .leaderboard-row.current-user {
        background: #eff6ff;
    }

    .rank-badge {
        font-size: 1.5rem;
        font-weight: 700;
        width: 50px;
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
    }

    /* Sidebar styling */
    .css-1d391kg {
        background: #f8fafc;
    }

    /* Form inputs */
    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid #e2e8f0;
        padding: 0.75rem 1rem;
    }

    .stSelectbox > div > div {
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

# Database functions
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  email TEXT UNIQUE NOT NULL,
                  name TEXT NOT NULL,
                  is_admin INTEGER DEFAULT 0,
                  created_at DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    c.execute('''CREATE TABLE IF NOT EXISTS tournaments
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  sport TEXT NOT NULL,
                  start_date DATE NOT NULL,
                  end_date DATE NOT NULL,
                  status TEXT DEFAULT 'upcoming',
                  points_per_correct INTEGER DEFAULT 10,
                  created_at DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    c.execute('''CREATE TABLE IF NOT EXISTS fixtures
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  tournament_id INTEGER NOT NULL,
                  team1 TEXT NOT NULL,
                  team2 TEXT NOT NULL,
                  match_date DATETIME NOT NULL,
                  result TEXT,
                  status TEXT DEFAULT 'upcoming',
                  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (tournament_id) REFERENCES tournaments(id))''')

    c.execute('''CREATE TABLE IF NOT EXISTS predictions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  fixture_id INTEGER NOT NULL,
                  predicted_winner TEXT NOT NULL,
                  is_correct INTEGER,
                  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id),
                  FOREIGN KEY (fixture_id) REFERENCES fixtures(id),
                  UNIQUE(user_id, fixture_id))''')

    # Create admin user if not exists
    c.execute("SELECT id FROM users WHERE email = ?", (ADMIN_EMAIL,))
    if not c.fetchone():
        c.execute("INSERT INTO users (email, name, is_admin) VALUES (?, ?, 1)",
                  (ADMIN_EMAIL, "Chirag Srinivas"))

    conn.commit()
    conn.close()

def get_db():
    return sqlite3.connect(DB_PATH)

def get_user(email):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    if user:
        return {"id": user[0], "email": user[1], "name": user[2], "is_admin": user[3]}
    return None

def create_user(email, name):
    conn = get_db()
    c = conn.cursor()
    is_admin = 1 if email == ADMIN_EMAIL else 0
    try:
        c.execute("INSERT INTO users (email, name, is_admin) VALUES (?, ?, ?)",
                  (email, name, is_admin))
        conn.commit()
        user_id = c.lastrowid
        conn.close()
        return {"id": user_id, "email": email, "name": name, "is_admin": is_admin}
    except sqlite3.IntegrityError:
        conn.close()
        return None

def get_tournaments():
    conn = get_db()
    df = pd.read_sql_query("""
        SELECT t.*,
               COUNT(f.id) as fixture_count,
               SUM(CASE WHEN f.status = 'completed' THEN 1 ELSE 0 END) as completed_fixtures
        FROM tournaments t
        LEFT JOIN fixtures f ON t.id = f.tournament_id
        GROUP BY t.id
        ORDER BY
            CASE t.status
                WHEN 'active' THEN 1
                WHEN 'upcoming' THEN 2
                ELSE 3
            END, t.start_date DESC
    """, conn)
    conn.close()
    return df

def get_fixtures(tournament_id=None):
    conn = get_db()
    query = """
        SELECT f.*, t.name as tournament_name, t.sport, t.points_per_correct
        FROM fixtures f
        JOIN tournaments t ON f.tournament_id = t.id
    """
    if tournament_id:
        query += f" WHERE f.tournament_id = {tournament_id}"
    query += " ORDER BY f.match_date ASC"
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_user_prediction(user_id, fixture_id):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM predictions WHERE user_id = ? AND fixture_id = ?",
              (user_id, fixture_id))
    pred = c.fetchone()
    conn.close()
    if pred:
        return {"id": pred[0], "predicted_winner": pred[3], "is_correct": pred[4]}
    return None

def save_prediction(user_id, fixture_id, predicted_winner):
    conn = get_db()
    c = conn.cursor()
    try:
        c.execute("""INSERT INTO predictions (user_id, fixture_id, predicted_winner)
                     VALUES (?, ?, ?)
                     ON CONFLICT(user_id, fixture_id)
                     DO UPDATE SET predicted_winner = ?""",
                  (user_id, fixture_id, predicted_winner, predicted_winner))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        conn.close()
        return False

def get_leaderboard(tournament_id=None):
    conn = get_db()
    query = """
        SELECT
            u.id as user_id,
            u.name,
            u.email,
            COUNT(p.id) as total_predictions,
            SUM(CASE WHEN p.is_correct = 1 THEN 1 ELSE 0 END) as correct_predictions,
            SUM(CASE WHEN p.is_correct = 1 THEN t.points_per_correct ELSE 0 END) as points
        FROM users u
        JOIN predictions p ON u.id = p.user_id
        JOIN fixtures f ON p.fixture_id = f.id
        JOIN tournaments t ON f.tournament_id = t.id
    """
    if tournament_id:
        query += f" WHERE t.id = {tournament_id}"
    query += """
        GROUP BY u.id
        ORDER BY points DESC, correct_predictions DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_user_predictions(user_id):
    conn = get_db()
    df = pd.read_sql_query(f"""
        SELECT p.*, f.team1, f.team2, f.match_date, f.result, f.status,
               t.name as tournament_name, t.points_per_correct
        FROM predictions p
        JOIN fixtures f ON p.fixture_id = f.id
        JOIN tournaments t ON f.tournament_id = t.id
        WHERE p.user_id = {user_id}
        ORDER BY f.match_date DESC
    """, conn)
    conn.close()
    return df

# Initialize database
init_db()

# Session state initialization
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'tournaments'
if 'prediction_message' not in st.session_state:
    st.session_state.prediction_message = None

# Login/Register page
def show_auth():
    st.markdown("""
    <div class="main-header">
        <h1>🏆 Sports Prediction Portal</h1>
        <p>Predict. Compete. Win.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])

        with tab1:
            st.markdown("### Welcome Back!")
            email = st.text_input("Email", key="login_email", placeholder="your.email@company.com")
            if st.button("Login", key="login_btn", use_container_width=True):
                if email:
                    user = get_user(email)
                    if user:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.error("User not found. Please register first.")
                else:
                    st.error("Please enter your email")

        with tab2:
            st.markdown("### Create Account")
            name = st.text_input("Name", key="reg_name", placeholder="Your Name")
            email = st.text_input("Email", key="reg_email", placeholder="your.email@company.com")
            if st.button("Register", key="reg_btn", use_container_width=True):
                if name and email:
                    user = create_user(email, name)
                    if user:
                        st.session_state.user = user
                        st.success("Registration successful!")
                        st.rerun()
                    else:
                        st.error("User already exists. Please login.")
                else:
                    st.error("Please fill all fields")

# Main app
def show_main():
    user = st.session_state.user
    is_admin = user['email'] == ADMIN_EMAIL

    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👋 Hello, {user['name']}!")
        if is_admin:
            st.markdown("🔐 **Admin Access**")

        st.markdown("---")

        if st.button("🏆 Tournaments", use_container_width=True):
            st.session_state.page = 'tournaments'
            st.rerun()
        if st.button("🎯 My Predictions", use_container_width=True):
            st.session_state.page = 'predictions'
            st.rerun()
        if st.button("🏅 Leaderboard", use_container_width=True):
            st.session_state.page = 'leaderboard'
            st.rerun()

        if is_admin:
            st.markdown("---")
            st.markdown("### Admin Panel")
            if st.button("➕ Manage Tournaments", use_container_width=True):
                st.session_state.page = 'admin_tournaments'
                st.rerun()
            if st.button("📋 Manage Fixtures", use_container_width=True):
                st.session_state.page = 'admin_fixtures'
                st.rerun()
            if st.button("✅ Enter Results", use_container_width=True):
                st.session_state.page = 'admin_results'
                st.rerun()

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user = None
            st.rerun()

    # Main content
    page = st.session_state.page

    if page == 'tournaments':
        show_tournaments()
    elif page == 'fixtures':
        show_fixtures()
    elif page == 'predictions':
        show_my_predictions()
    elif page == 'leaderboard':
        show_leaderboard()
    elif page == 'admin_tournaments':
        show_admin_tournaments()
    elif page == 'admin_fixtures':
        show_admin_fixtures()
    elif page == 'admin_results':
        show_admin_results()

def show_tournaments():
    st.markdown("""
    <div class="main-header">
        <h1>🏆 Tournaments</h1>
        <p>Select a tournament to view fixtures and make predictions</p>
    </div>
    """, unsafe_allow_html=True)

    tournaments = get_tournaments()

    if tournaments.empty:
        st.info("🏟️ No tournaments available yet. Check back later!")
        return

    cols = st.columns(2)
    for idx, row in tournaments.iterrows():
        with cols[idx % 2]:
            status_class = f"status-{row['status']}"
            completed = row['completed_fixtures'] or 0
            total = row['fixture_count'] or 0
            progress = (completed / total * 100) if total > 0 else 0

            st.markdown(f"""
            <div class="tournament-card {row['status']}">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <span style="background: #f1f5f9; padding: 0.25rem 0.75rem; border-radius: 20px; font-size: 0.75rem; font-weight: 600; text-transform: uppercase;">{row['sport']}</span>
                    <span class="status-badge {status_class}">{row['status']}</span>
                </div>
                <h3 style="margin: 0.5rem 0;">{row['name']}</h3>
                <p style="color: #64748b; font-size: 0.875rem;">📅 {row['start_date']} - {row['end_date']}</p>
                <div style="background: #e2e8f0; border-radius: 4px; height: 8px; margin: 1rem 0;">
                    <div style="background: linear-gradient(90deg, #6366f1, #818cf8); height: 100%; width: {progress}%; border-radius: 4px;"></div>
                </div>
                <p style="color: #64748b; font-size: 0.8rem;">{int(completed)}/{int(total)} matches completed</p>
                <p style="color: #64748b; font-size: 0.875rem;">⭐ {row['points_per_correct']} points per correct prediction</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"View Fixtures →", key=f"view_{row['id']}", use_container_width=True):
                st.session_state.selected_tournament = row['id']
                st.session_state.page = 'fixtures'
                st.rerun()

def show_fixtures():
    if 'selected_tournament' not in st.session_state:
        st.session_state.page = 'tournaments'
        st.rerun()
        return

    tournament_id = st.session_state.selected_tournament
    fixtures = get_fixtures(tournament_id)

    if st.button("← Back to Tournaments"):
        st.session_state.page = 'tournaments'
        st.rerun()

    if fixtures.empty:
        st.info("📋 No fixtures available for this tournament yet.")
        return

    tournament_name = fixtures.iloc[0]['tournament_name']
    st.markdown(f"""
    <div class="main-header">
        <h1>📋 {tournament_name}</h1>
        <p>Make your predictions for upcoming matches</p>
    </div>
    """, unsafe_allow_html=True)

    # Show success message if prediction was just submitted
    if st.session_state.prediction_message:
        st.success(st.session_state.prediction_message)
        st.session_state.prediction_message = None

    user_id = st.session_state.user['id']

    for idx, fixture in fixtures.iterrows():
        prediction = get_user_prediction(user_id, fixture['id'])
        can_predict = fixture['status'] == 'upcoming' and datetime.strptime(fixture['match_date'], '%Y-%m-%d %H:%M:%S') > datetime.now()

        result_class = ""
        if prediction and fixture['result']:
            result_class = "correct" if prediction['is_correct'] == 1 else "incorrect"

        with st.container():
            st.markdown(f"""
            <div class="fixture-card {result_class}">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <span style="color: #64748b; font-size: 0.875rem;">📅 {fixture['match_date']}</span>
                    <span class="status-badge status-{fixture['status']}">{fixture['status']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            col1, col2, col3 = st.columns([2, 1, 2])

            with col1:
                team1_style = "background: #d1fae5; border: 2px solid #10b981;" if fixture['result'] == 'team1' else "background: #f1f5f9;"
                st.markdown(f"""
                <div style="{team1_style} padding: 1rem; border-radius: 12px; text-align: center;">
                    <strong style="font-size: 1.1rem;">{fixture['team1']}</strong>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown("""
                <div style="text-align: center; padding: 1rem;">
                    <span style="background: #6366f1; color: white; padding: 0.5rem 1rem; border-radius: 50%; font-weight: 700;">VS</span>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                team2_style = "background: #d1fae5; border: 2px solid #10b981;" if fixture['result'] == 'team2' else "background: #f1f5f9;"
                st.markdown(f"""
                <div style="{team2_style} padding: 1rem; border-radius: 12px; text-align: center;">
                    <strong style="font-size: 1.1rem;">{fixture['team2']}</strong>
                </div>
                """, unsafe_allow_html=True)

            if fixture['result']:
                result_text = "Draw" if fixture['result'] == 'draw' else (fixture['team1'] if fixture['result'] == 'team1' else fixture['team2'])
                st.markdown(f"**Result:** {result_text} {'wins' if fixture['result'] != 'draw' else ''}")

            if prediction:
                pred_text = "Draw" if prediction['predicted_winner'] == 'draw' else (fixture['team1'] if prediction['predicted_winner'] == 'team1' else fixture['team2'])
                icon = "✅" if prediction['is_correct'] == 1 else ("❌" if prediction['is_correct'] == 0 else "⏳")
                st.markdown(f"**Your prediction:** {pred_text} {icon}")

            if can_predict:
                st.markdown("#### 🎯 Make Your Prediction")

                # Get current prediction if exists
                current_pred = prediction['predicted_winner'] if prediction else None

                # Create options for selection
                options = [fixture['team1'], "Draw", fixture['team2']]
                option_values = ['team1', 'draw', 'team2']

                # Determine default index based on current prediction
                default_idx = 0
                if current_pred:
                    if current_pred in option_values:
                        default_idx = option_values.index(current_pred)

                # Radio button for selection
                selected_option = st.radio(
                    "Select the winner:",
                    options=options,
                    index=default_idx,
                    key=f"radio_{fixture['id']}",
                    horizontal=True
                )

                # Get the value for the selected option
                selected_value = option_values[options.index(selected_option)]

                # Submit button
                if st.button("✅ Submit Prediction", key=f"submit_{fixture['id']}", use_container_width=True):
                    save_prediction(user_id, fixture['id'], selected_value)
                    st.session_state.prediction_message = f"Your prediction: {selected_option}"
                    st.rerun()

            st.markdown("---")

def show_my_predictions():
    st.markdown("""
    <div class="main-header">
        <h1>🎯 My Predictions</h1>
        <p>Track your prediction history and accuracy</p>
    </div>
    """, unsafe_allow_html=True)

    user_id = st.session_state.user['id']
    predictions = get_user_predictions(user_id)

    if predictions.empty:
        st.info("🎯 You haven't made any predictions yet. Go to Tournaments to start!")
        return

    # Stats
    total = len(predictions)
    correct = len(predictions[predictions['is_correct'] == 1])
    incorrect = len(predictions[predictions['is_correct'] == 0])
    pending = len(predictions[predictions['is_correct'].isna()])
    accuracy = (correct / (correct + incorrect) * 100) if (correct + incorrect) > 0 else 0

    cols = st.columns(5)
    stats = [
        ("Total", total, ""),
        ("Correct", correct, "stat-correct"),
        ("Incorrect", incorrect, "stat-incorrect"),
        ("Pending", pending, "stat-pending"),
        ("Accuracy", f"{accuracy:.0f}%", "")
    ]

    for col, (label, value, css_class) in zip(cols, stats):
        with col:
            st.markdown(f"""
            <div class="stat-card {css_class}">
                <div class="stat-value">{value}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("### Prediction History")

    for idx, pred in predictions.iterrows():
        result_class = ""
        if pred['is_correct'] == 1:
            result_class = "correct"
        elif pred['is_correct'] == 0:
            result_class = "incorrect"

        pred_text = "Draw" if pred['predicted_winner'] == 'draw' else (pred['team1'] if pred['predicted_winner'] == 'team1' else pred['team2'])

        st.markdown(f"""
        <div class="fixture-card {result_class}">
            <div style="font-size: 0.75rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.05em;">{pred['tournament_name']}</div>
            <div style="font-weight: 700; margin: 0.5rem 0;">{pred['team1']} vs {pred['team2']}</div>
            <div style="color: #64748b; font-size: 0.875rem;">📅 {pred['match_date']}</div>
            <div style="margin-top: 0.5rem; padding-top: 0.5rem; border-top: 1px solid #e2e8f0;">
                Your pick: <strong>{pred_text}</strong>
                {f" ✅ +{pred['points_per_correct']} pts" if pred['is_correct'] == 1 else (" ❌" if pred['is_correct'] == 0 else " ⏳ Awaiting result")}
            </div>
        </div>
        """, unsafe_allow_html=True)

def show_leaderboard():
    st.markdown("""
    <div class="main-header">
        <h1>🏅 Leaderboard</h1>
        <p>See who's leading the predictions</p>
    </div>
    """, unsafe_allow_html=True)

    tournaments = get_tournaments()
    tournament_options = {"Global": None}
    tournament_options.update({row['name']: row['id'] for _, row in tournaments.iterrows()})

    selected = st.selectbox("Select Tournament", options=list(tournament_options.keys()))
    tournament_id = tournament_options[selected]

    leaderboard = get_leaderboard(tournament_id)

    if leaderboard.empty:
        st.info("🏅 No predictions made yet. Be the first to appear on the leaderboard!")
        return

    user_id = st.session_state.user['id']

    for idx, row in leaderboard.iterrows():
        rank = idx + 1
        is_current = row['user_id'] == user_id
        rank_emoji = "🥇" if rank == 1 else ("🥈" if rank == 2 else ("🥉" if rank == 3 else f"#{rank}"))
        accuracy = (row['correct_predictions'] / row['total_predictions'] * 100) if row['total_predictions'] > 0 else 0

        bg_color = "#eff6ff" if is_current else "white"
        if rank == 1:
            bg_color = "linear-gradient(90deg, rgba(251, 191, 36, 0.15), transparent)"
        elif rank == 2:
            bg_color = "linear-gradient(90deg, rgba(156, 163, 175, 0.15), transparent)"
        elif rank == 3:
            bg_color = "linear-gradient(90deg, rgba(180, 83, 9, 0.1), transparent)"

        st.markdown(f"""
        <div style="background: {bg_color}; padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 0.5rem; display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 1rem;">
                <span style="font-size: 1.5rem; font-weight: 700; width: 50px;">{rank_emoji}</span>
                <div>
                    <div style="font-weight: 600;">{row['name']} {"(You)" if is_current else ""}</div>
                    <div style="color: #64748b; font-size: 0.875rem;">{int(row['total_predictions'])} predictions • {accuracy:.0f}% accuracy</div>
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.5rem; font-weight: 700; color: #6366f1;">{int(row['points'])}</div>
                <div style="color: #64748b; font-size: 0.75rem;">points</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def show_admin_tournaments():
    if st.session_state.user['email'] != ADMIN_EMAIL:
        st.error("Access denied")
        return

    st.markdown("""
    <div class="main-header">
        <h1>➕ Manage Tournaments</h1>
        <p>Create and manage tournaments</p>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("➕ Add New Tournament", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Tournament Name")
            sport = st.selectbox("Sport", ["Football", "Cricket", "Basketball", "Tennis", "Other"])
        with col2:
            start_date = st.date_input("Start Date")
            end_date = st.date_input("End Date")

        points = st.number_input("Points per Correct Prediction", min_value=1, value=10)
        status = st.selectbox("Status", ["upcoming", "active", "completed"])

        if st.button("Create Tournament", use_container_width=True):
            conn = get_db()
            c = conn.cursor()
            c.execute("""INSERT INTO tournaments (name, sport, start_date, end_date, status, points_per_correct)
                        VALUES (?, ?, ?, ?, ?, ?)""",
                      (name, sport.lower(), str(start_date), str(end_date), status, points))
            conn.commit()
            conn.close()
            st.success("Tournament created!")
            st.rerun()

    st.markdown("### Existing Tournaments")
    tournaments = get_tournaments()

    for idx, t in tournaments.iterrows():
        with st.expander(f"🏆 {t['name']}"):
            st.markdown(f"**Sport:** {t['sport']} | **Status:** {t['status']} | **Points:** {t['points_per_correct']}")
            st.markdown(f"**Dates:** {t['start_date']} - {t['end_date']}")

            col1, col2 = st.columns(2)
            with col1:
                new_status = st.selectbox("Update Status", ["upcoming", "active", "completed"],
                                         index=["upcoming", "active", "completed"].index(t['status']),
                                         key=f"status_{t['id']}")
                if st.button("Update", key=f"update_{t['id']}"):
                    conn = get_db()
                    c = conn.cursor()
                    c.execute("UPDATE tournaments SET status = ? WHERE id = ?", (new_status, t['id']))
                    conn.commit()
                    conn.close()
                    st.success("Updated!")
                    st.rerun()
            with col2:
                if st.button("🗑️ Delete", key=f"delete_{t['id']}", type="secondary"):
                    conn = get_db()
                    c = conn.cursor()
                    c.execute("DELETE FROM fixtures WHERE tournament_id = ?", (t['id'],))
                    c.execute("DELETE FROM tournaments WHERE id = ?", (t['id'],))
                    conn.commit()
                    conn.close()
                    st.success("Deleted!")
                    st.rerun()

def show_admin_fixtures():
    if st.session_state.user['email'] != ADMIN_EMAIL:
        st.error("Access denied")
        return

    st.markdown("""
    <div class="main-header">
        <h1>📋 Manage Fixtures</h1>
        <p>Add and manage match fixtures</p>
    </div>
    """, unsafe_allow_html=True)

    tournaments = get_tournaments()
    if tournaments.empty:
        st.warning("Create a tournament first")
        return

    with st.expander("➕ Add New Fixture", expanded=True):
        tournament_options = {row['name']: row['id'] for _, row in tournaments.iterrows()}
        selected_tournament = st.selectbox("Tournament", options=list(tournament_options.keys()))

        col1, col2 = st.columns(2)
        with col1:
            team1 = st.text_input("Team 1")
        with col2:
            team2 = st.text_input("Team 2")

        match_date = st.date_input("Match Date")
        match_time = st.time_input("Match Time")

        if st.button("Add Fixture", use_container_width=True):
            tournament_id = tournament_options[selected_tournament]
            match_datetime = f"{match_date} {match_time}"
            conn = get_db()
            c = conn.cursor()
            c.execute("""INSERT INTO fixtures (tournament_id, team1, team2, match_date)
                        VALUES (?, ?, ?, ?)""",
                      (tournament_id, team1, team2, match_datetime))
            conn.commit()
            conn.close()
            st.success("Fixture added!")
            st.rerun()

    st.markdown("### Existing Fixtures")

    filter_tournament = st.selectbox("Filter by Tournament", ["All"] + list(tournament_options.keys()))

    if filter_tournament == "All":
        fixtures = get_fixtures()
    else:
        fixtures = get_fixtures(tournament_options[filter_tournament])

    for idx, f in fixtures.iterrows():
        with st.expander(f"⚽ {f['team1']} vs {f['team2']}"):
            st.markdown(f"**Tournament:** {f['tournament_name']}")
            st.markdown(f"**Date:** {f['match_date']}")
            st.markdown(f"**Status:** {f['status']}")
            if f['result']:
                result_text = "Draw" if f['result'] == 'draw' else (f['team1'] if f['result'] == 'team1' else f['team2'])
                st.markdown(f"**Result:** {result_text}")

            if st.button("🗑️ Delete Fixture", key=f"del_fix_{f['id']}"):
                conn = get_db()
                c = conn.cursor()
                c.execute("DELETE FROM predictions WHERE fixture_id = ?", (f['id'],))
                c.execute("DELETE FROM fixtures WHERE id = ?", (f['id'],))
                conn.commit()
                conn.close()
                st.success("Deleted!")
                st.rerun()

def show_admin_results():
    if st.session_state.user['email'] != ADMIN_EMAIL:
        st.error("Access denied")
        return

    st.markdown("""
    <div class="main-header">
        <h1>✅ Enter Results</h1>
        <p>Record match results and score predictions</p>
    </div>
    """, unsafe_allow_html=True)

    fixtures = get_fixtures()
    pending_fixtures = fixtures[(fixtures['result'].isna()) | (fixtures['result'] == '')]

    if pending_fixtures.empty:
        st.info("No fixtures pending results")
        return

    for idx, f in pending_fixtures.iterrows():
        st.markdown(f"""
        <div class="fixture-card">
            <div style="font-size: 0.75rem; color: #94a3b8; text-transform: uppercase;">{f['tournament_name']}</div>
            <div style="font-weight: 700; font-size: 1.2rem; margin: 0.5rem 0;">{f['team1']} vs {f['team2']}</div>
            <div style="color: #64748b;">📅 {f['match_date']}</div>
        </div>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button(f"🏆 {f['team1']} Wins", key=f"res_t1_{f['id']}", use_container_width=True):
                save_result(f['id'], 'team1')
                st.rerun()
        with col2:
            if st.button("🤝 Draw", key=f"res_draw_{f['id']}", use_container_width=True):
                save_result(f['id'], 'draw')
                st.rerun()
        with col3:
            if st.button(f"🏆 {f['team2']} Wins", key=f"res_t2_{f['id']}", use_container_width=True):
                save_result(f['id'], 'team2')
                st.rerun()

        st.markdown("---")

def save_result(fixture_id, result):
    conn = get_db()
    c = conn.cursor()

    # Update fixture
    c.execute("UPDATE fixtures SET result = ?, status = 'completed' WHERE id = ?",
              (result, fixture_id))

    # Score predictions
    c.execute("""UPDATE predictions
                 SET is_correct = CASE WHEN predicted_winner = ? THEN 1 ELSE 0 END
                 WHERE fixture_id = ?""", (result, fixture_id))

    conn.commit()
    conn.close()
    st.success("Result saved and predictions scored!")

# Main app flow
if st.session_state.user is None:
    show_auth()
else:
    show_main()
