
import streamlit as st
from google import genai
from google.genai import types
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
import cv2
import av
import os
import threading
import requests
import re
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
FIREBASE_API_KEY = os.getenv("FIREBASE_API_KEY")
FIREBASE_PROJECT_ID = os.getenv("FIREBASE_PROJECT_ID", "interviewsenseai")
FIRESTORE_URL = f"https://firestore.googleapis.com/v1/projects/{FIREBASE_PROJECT_ID}/databases/(default)/documents"

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

st.set_page_config(page_title="InterviewSense AI", page_icon="\U0001F399", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700&family=Playfair+Display:ital,wght@1,600&display=swap');
:root {
    --ink:#1c1b22; --ink-soft:#302d35; --ivory:#f5f2ec; --paper:#fffdf9;
    --gold:#b8955a; --gold-light:#ead8b7; --plum:#765866;
    --text:#28242b; --muted:#80777d; --line:#e3ddd5;
}
.stApp { background: var(--ivory); color: var(--text); font-family: 'DM Sans', sans-serif; }
.stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button { font-family: 'DM Sans', sans-serif; }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], #MainMenu, footer { display: none !important; }
.block-container { padding-top: 2.2rem; max-width: 1100px; }

h1, h2, h3 { font-family: 'Manrope', sans-serif !important; font-weight: 600 !important; letter-spacing: -0.5px; color: var(--text); }
.eyebrow { font: 700 10px 'Manrope', sans-serif; letter-spacing: 2.1px; color: #857980; text-transform: uppercase; margin-bottom: 8px; }
h1.hero { font: 600 clamp(36px, 4vw, 54px)/1.1 'Manrope', sans-serif !important; letter-spacing: -2.4px; margin: 8px 0 14px; padding: 0; color: var(--text); }
h1.hero em { font-family: 'Playfair Display', serif; font-style: italic; color: var(--plum); letter-spacing: -1px; }
p.hero-sub { color: var(--muted); max-width: 620px; font-size: 15px; line-height: 1.65; margin-bottom: 4px; }

/* Sidebar */
section[data-testid="stSidebar"] { background: var(--ink); }
section[data-testid="stSidebar"] * { color: #ded8d2; }
section[data-testid="stSidebar"] hr { border-color: #37343d; }
.side-logo { display: flex; align-items: center; gap: 11px; padding: 6px 0 12px; }
.side-logo strong { color: #fffaf3 !important; font: 600 16px 'Manrope', sans-serif; display: block; }
.side-logo .tag { color: #948a91 !important; font-size: 8px; letter-spacing: 2px; font-weight: 700; display: block; margin-top: 3px; }
.side-user { color: #948a91 !important; font-size: 12px; padding-bottom: 6px; }

/* Buttons */
.stButton > button {
    background: var(--ink); color: #fff4df; border: 0; border-radius: 9px;
    padding: 0.6rem 1.2rem; font-weight: 700; font-size: 13px; transition: 0.2s;
}
.stButton > button p { color: #fff4df !important; font-weight: 700; }
.stButton > button:hover, .stButton > button:focus:not(:active) {
    background: var(--ink-soft); color: #fff4df; border: 0;
    box-shadow: 0 8px 22px rgba(28, 27, 34, 0.18); transform: translateY(-1px);
}
section[data-testid="stSidebar"] .stButton > button { background: transparent; border: 1px solid #37343d; box-shadow: none; }
section[data-testid="stSidebar"] .stButton > button p { color: #ded8d2 !important; }
section[data-testid="stSidebar"] .stButton > button:hover { border-color: var(--gold); background: transparent; }
section[data-testid="stSidebar"] .stButton > button:hover p { color: var(--gold-light) !important; }

/* Inputs */
div[data-baseweb="input"], div[data-baseweb="textarea"] {
    background: #faf8f4 !important; border: 1px solid #ddd7cf !important; border-radius: 9px !important;
}
div[data-baseweb="input"]:focus-within, div[data-baseweb="textarea"]:focus-within {
    border-color: var(--gold) !important; box-shadow: 0 0 0 3px rgba(184, 149, 90, 0.13);
}
div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea { background: transparent !important; color: var(--text); }

/* Cards (containers with keys) */
.st-key-role_card, .st-key-questions_card {
    background: var(--paper); border: 1px solid var(--line); border-radius: 15px;
    padding: 24px 28px; box-shadow: 0 16px 46px rgba(38, 29, 33, 0.06); margin-bottom: 18px;
}

/* Tabs as pills */
.stTabs [data-baseweb="tab-list"] { gap: 5px; background: #fafbf8; padding: 6px; border: 1px solid var(--line); border-radius: 10px; }
.stTabs [data-baseweb="tab"] { height: auto; padding: 9px 14px; border-radius: 7px; font-weight: 600; }
.stTabs [aria-selected="true"] { background: #f1e6d5; color: #6f512c; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }

/* Metrics + expanders */
div[data-testid="stMetric"] {
    background: var(--paper); border: 1px solid var(--line); padding: 20px 22px;
    border-radius: 14px; box-shadow: 0 16px 46px rgba(38, 29, 33, 0.05);
}
div[data-testid="stMetricValue"] { font-family: 'Manrope', sans-serif; font-weight: 600; letter-spacing: -1px; }
div[data-testid="stExpander"] { background: var(--paper); border: 1px solid var(--line); border-radius: 12px; }

/* Workflow strip */
.wf { display: flex; align-items: center; gap: 12px; margin: 22px 0 24px; }
.wf i { width: 35px; height: 1px; background: #d9d2ca; display: block; }
.wf-step { display: flex; align-items: center; gap: 9px; }
.wf-step b { width: 26px; height: 26px; border-radius: 50%; border: 1px solid #d6d0c8; display: grid; place-items: center; font: 700 9px 'Manrope', sans-serif; color: #908a8e; background: #f7f5f0; }
.wf-step.on b { background: var(--ink); color: #fff4dd; border-color: var(--ink); box-shadow: 0 0 0 4px #e8e2db; }
.wf-step strong, .wf-step small { display: block; line-height: 1.2; }
.wf-step strong { font-size: 11px; color: #45403f; }
.wf-step small { font-size: 9px; color: #9b9496; margin-top: 2px; }
</style>
""", unsafe_allow_html=True)

BRAND_SVG = '<svg width="38" height="38" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg"><rect width="40" height="40" rx="11" fill="#b8955a"/><path d="M10.5 11.5 19.8 29 29.5 11.5h-5.4l-4.3 9-4.1-9h-5.2Z" fill="#1c1b22"/><path d="M12.8 24.5h3.3l1.7-3.2 2.2 5.2 2.1-4h5.1" fill="none" stroke="#1c1b22" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>'

WORKFLOW_HTML = '<div class="wf"><div class="wf-step on"><b>01</b><span><strong>Configure</strong><small>Set your target</small></span></div><i></i><div class="wf-step"><b>02</b><span><strong>Practice</strong><small>Record your answer</small></span></div><i></i><div class="wf-step"><b>03</b><span><strong>Review</strong><small>Apply your coaching</small></span></div></div>'

def render_hero():
    st.markdown(
        '<div class="eyebrow">PERSONAL INTERVIEW STUDIO</div>'
        '<h1 class="hero">Practice with purpose.<br><em>Perform with confidence.</em></h1>'
        '<p class="hero-sub">Your private AI coach for sharper answers, stronger delivery, and measurable progress.</p>',
        unsafe_allow_html=True,
    )




# ---------- Firebase Auth helper functions ----------
def firebase_signup(email, password):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_API_KEY}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    response = requests.post(url, json=payload)
    return response.json()

def firebase_login(email, password):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
    payload = {"email": email, "password": password, "returnSecureToken": True}
    response = requests.post(url, json=payload)
    return response.json()

def firebase_reset_password(email):
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={FIREBASE_API_KEY}"
    payload = {"requestType": "PASSWORD_RESET", "email": email}
    response = requests.post(url, json=payload)
    return response.json()

# ---------- Firestore helper functions ----------
def save_session(mode, exam, question, feedback_text, eye_contact=None):
    user = st.session_state["user"]
    match = re.search(r"Score:\s*\**\s*(\d+)", feedback_text)
    score = int(match.group(1)) if match else 0
    fields = {
        "mode": {"stringValue": mode},
        "exam": {"stringValue": exam or ""},
        "question": {"stringValue": question},
        "feedback": {"stringValue": feedback_text},
        "score": {"integerValue": str(score)},
        "createdAt": {"timestampValue": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")},
    }
    if eye_contact is not None:
        fields["eyeContact"] = {"doubleValue": eye_contact}
    url = f"{FIRESTORE_URL}/users/{user['uid']}/sessions"
    headers = {"Authorization": f"Bearer {user['idToken']}"}
    r = requests.post(url, json={"fields": fields}, headers=headers)
    if r.status_code != 200:
        st.warning("Could not save this session to your history.")

def load_sessions():
    user = st.session_state["user"]
    url = f"{FIRESTORE_URL}/users/{user['uid']}/sessions?orderBy=createdAt%20desc&pageSize=50"
    headers = {"Authorization": f"Bearer {user['idToken']}"}
    r = requests.get(url, headers=headers)
    sessions = []
    if r.status_code == 200:
        for doc in r.json().get("documents", []):
            f = doc["fields"]
            sessions.append({
                "mode": f.get("mode", {}).get("stringValue", ""),
                "exam": f.get("exam", {}).get("stringValue", ""),
                "question": f.get("question", {}).get("stringValue", ""),
                "feedback": f.get("feedback", {}).get("stringValue", ""),
                "score": int(f.get("score", {}).get("integerValue", 0)),
                "eyeContact": f.get("eyeContact", {}).get("doubleValue"),
                "createdAt": f.get("createdAt", {}).get("timestampValue", "")[:16].replace("T", " "),
            })
    return sessions

# ---------- Login / Signup gate ----------
if "user" not in st.session_state:
    render_hero()
    login_col1, login_col2, login_col3 = st.columns([1, 2, 1])
    with login_col2:
        st.subheader("Sign in to your studio")
        auth_tab1, auth_tab2, auth_tab3 = st.tabs(["Login", "Sign Up", "Forgot Password"])

        with auth_tab1:
            login_email = st.text_input("Email", key="login_email")
            login_password = st.text_input("Password", type="password", key="login_password")
            if st.button("Login"):
                if login_email and login_password:
                    result = firebase_login(login_email, login_password)
                    if "idToken" in result:
                        st.session_state["user"] = {
                            "email": login_email,
                            "uid": result["localId"],
                            "idToken": result["idToken"]
                        }
                        st.success("Logged in successfully!")
                        st.rerun()
                    else:
                        error_message = result.get("error", {}).get("message", "Login failed")
                        st.error(f"Login failed: {error_message}")
                else:
                    st.warning("Please enter both email and password.")

        with auth_tab2:
            signup_email = st.text_input("Email", key="signup_email")
            signup_password = st.text_input("Password (min 6 characters)", type="password", key="signup_password")
            if st.button("Sign Up"):
                if signup_email and signup_password:
                    result = firebase_signup(signup_email, signup_password)
                    if "idToken" in result:
                        st.session_state["user"] = {
                            "email": signup_email,
                            "uid": result["localId"],
                            "idToken": result["idToken"]
                        }
                        st.success("Account created successfully!")
                        st.rerun()
                    else:
                        error_message = result.get("error", {}).get("message", "Sign up failed")
                        st.error(f"Sign up failed: {error_message}")
                else:
                    st.warning("Please enter both email and password.")

        with auth_tab3:
            st.write("Enter your email and we will send you a link to reset your password.")
            reset_email = st.text_input("Email", key="reset_email")
            if st.button("Send Reset Link"):
                if reset_email:
                    result = firebase_reset_password(reset_email)
                    if "email" in result:
                        st.success("Reset link sent. Check your inbox (and spam folder).")
                    else:
                        error_message = result.get("error", {}).get("message", "Could not send reset link")
                        st.error(f"Failed: {error_message}")
                else:
                    st.warning("Please enter your email.")

    st.stop()  # Stop here if not logged in - nothing below this runs

# ---------- If we reach here, user is logged in ----------
st.sidebar.markdown('<div class="side-logo">' + BRAND_SVG + '<div><strong>InterviewSense AI</strong><span class="tag">PRESENCE INTELLIGENCE</span></div></div>', unsafe_allow_html=True)
st.sidebar.markdown(f'<div class="side-user">{st.session_state["user"]["email"]}</div>', unsafe_allow_html=True)
st.sidebar.divider()
if st.sidebar.button("Logout"):
    for k in ["user", "history", "history_loaded", "questions", "exam"]:
        st.session_state.pop(k, None)
    st.rerun()

page = st.sidebar.radio("Menu", ["Practice", "My History"])

if "history_loaded" not in st.session_state:
    st.session_state["history"] = load_sessions()
    st.session_state["history_loaded"] = True

if page == "My History":
    st.markdown('<div class="eyebrow">YOUR PROGRESS</div><h1 class="hero">Practice history</h1><p class="hero-sub">Every answer is a step toward showing up at your best.</p>', unsafe_allow_html=True)
    history = st.session_state["history"]
    if st.button("Refresh"):
        st.session_state["history"] = load_sessions()
        st.rerun()
    if not history:
        st.info("No sessions yet. Complete a practice to see it here.")
    else:
        scores = [h["score"] for h in history]
        c1, c2 = st.columns(2)
        c1.metric("Sessions", len(history))
        c2.metric("Average Score", f"{round(sum(scores) / len(scores))}/100")
        st.line_chart(list(reversed(scores)))
        for h in history:
            with st.expander(f"{h['createdAt']} | {h['exam']} | {h['mode']} | Score {h['score']}"):
                st.write(f"**Question:** {h['question']}")
                if h["eyeContact"] is not None:
                    st.write(f"**Eye contact:** {h['eyeContact']}%")
                st.write(h["feedback"])
    st.stop()

render_hero()
st.markdown(WORKFLOW_HTML, unsafe_allow_html=True)

# ---------- Video Processor for live eye-contact tracking ----------
class EyeContactProcessor(VideoProcessorBase):
    def __init__(self):
        self.lock = threading.Lock()
        self.total_frames = 0
        self.good_frames = 0

    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5)

        h, w = img.shape[:2]
        center_x, center_y = w / 2, h / 2

        status = "No face detected"
        color = (0, 0, 255)

        with self.lock:
            self.total_frames += 1

            if len(faces) > 0:
                (x, y, fw, fh) = max(faces, key=lambda f: f[2] * f[3])
                face_cx, face_cy = x + fw / 2, y + fh / 2
                offset_x = abs(face_cx - center_x) / w
                offset_y = abs(face_cy - center_y) / h

                if offset_x < 0.15 and offset_y < 0.15:
                    status = "Good eye contact"
                    color = (0, 255, 0)
                    self.good_frames += 1
                else:
                    status = "Looking away"
                    color = (0, 165, 255)

                cv2.rectangle(img, (x, y), (x + fw, y + fh), color, 2)

        cv2.putText(img, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        return av.VideoFrame.from_ndarray(img, format="bgr24")

# ---------- Step 1: Generate questions ----------
last_exam = st.session_state["history"][0]["exam"] if st.session_state.get("history") else ""
with st.container(key="role_card"):
    st.markdown('<div class="eyebrow">01 &nbsp;·&nbsp; SET YOUR DIRECTION</div>', unsafe_allow_html=True)
    exam_name = st.text_input("Role or exam", value=last_exam, placeholder="e.g. Product Manager, IELTS, UPSC")
    generate_clicked = st.button("Generate questions")

if generate_clicked:
    if exam_name:
        with st.spinner("AI is generating questions..."):
            prompt = f"Generate 5 realistic interview questions for {exam_name}. Just list the questions, numbered 1 to 5."
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt
            )
            st.session_state["questions"] = response.text
            st.session_state["exam"] = exam_name
    else:
        st.warning("Please enter an exam/role name first!")

if "questions" in st.session_state:
    with st.container(key="questions_card"):
        st.markdown('<div class="eyebrow">YOUR INTERVIEW SET</div>', unsafe_allow_html=True)
        st.write(st.session_state["questions"])

    st.markdown('<div class="eyebrow">02 &nbsp;·&nbsp; PRACTICE</div>', unsafe_allow_html=True)
    st.subheader("Answer a question")
    selected_question = st.text_area("Paste the question you're answering")

    tab1, tab2, tab3 = st.tabs(["Type Answer", "Speak Answer (Audio)", "Live Interview (Video + Audio)"])

    # ---------- TEXT ANSWER TAB ----------
    with tab1:
        user_answer = st.text_area("Type your answer here")
        if st.button("Get Feedback (Text)"):
            if selected_question and user_answer:
                with st.spinner("AI is analyzing your answer..."):
                    feedback_prompt = f"""
                    You are an expert interview coach. A candidate was asked this question:
                    "{selected_question}"

                    Their answer was:
                    "{user_answer}"

                    Give feedback in this exact format:
                    Score: (a number out of 100)
                    Strengths: (2-3 short bullet points)
                    Weaknesses: (2-3 short bullet points)
                    Suggestions: (2-3 short bullet points to improve)
                    """
                    feedback_response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=feedback_prompt
                    )
                    st.subheader("Your feedback")
                    st.write(feedback_response.text)
                    save_session("Text", st.session_state.get("exam", ""), selected_question, feedback_response.text)
                    st.session_state["history"] = load_sessions()
            else:
                st.warning("Please enter both the question and your answer!")

    # ---------- AUDIO ANSWER TAB ----------
    with tab2:
        st.write("Click the microphone below, speak your answer, then click stop.")
        audio_value = st.audio_input("Record your answer", key="audio_only")

        if audio_value is not None:
            st.audio(audio_value)

        if st.button("Get Feedback (Audio)"):
            if selected_question and audio_value is not None:
                with st.spinner("AI is listening and analyzing your answer..."):
                    audio_bytes = audio_value.read()
                    feedback_prompt = f"""
                    You are an expert interview coach. A candidate was asked this question:
                    "{selected_question}"

                    Listen to the attached audio recording of their spoken answer.

                    First, write out a transcript of what they said.
                    Then give feedback in this exact format:
                    Transcript: (what they said)
                    Score: (a number out of 100)
                    Strengths: (2-3 short bullet points)
                    Weaknesses: (2-3 short bullet points, including speaking clarity, pace, filler words like um/uh if present)
                    Suggestions: (2-3 short bullet points to improve)
                    """
                    feedback_response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=[
                            feedback_prompt,
                            types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav")
                        ]
                    )
                    st.subheader("Your feedback")
                    st.write(feedback_response.text)
                    save_session("Audio", st.session_state.get("exam", ""), selected_question, feedback_response.text)
                    st.session_state["history"] = load_sessions()
            else:
                st.warning("Please enter the question and record an answer first!")

    # ---------- LIVE VIDEO + AUDIO TAB ----------
    with tab3:
        st.write("Step 1: Click START and let the camera track your eye contact while you think and speak.")
        webrtc_ctx = webrtc_streamer(
            key="live-interview",
            video_processor_factory=EyeContactProcessor,
        )

        st.write("Step 2: Record your spoken answer below (you can do this while the camera is running).")
        audio_value_live = st.audio_input("Record your answer", key="audio_live")

        if audio_value_live is not None:
            st.audio(audio_value_live)

        if st.button("Get Full Feedback (Video + Audio)"):
            if not selected_question:
                st.warning("Please enter the question first!")
            elif audio_value_live is None:
                st.warning("Please record your audio answer first!")
            elif webrtc_ctx.video_processor is None:
                st.warning("Please click START on the camera first!")
            else:
                vp = webrtc_ctx.video_processor
                with vp.lock:
                    total = vp.total_frames
                    good = vp.good_frames

                eye_contact_percent = round((good / total) * 100, 1) if total > 0 else 0

                with st.spinner("AI is analyzing your full interview performance..."):
                    audio_bytes = audio_value_live.read()
                    feedback_prompt = f"""
                    You are an expert interview coach. A candidate was asked this question:
                    "{selected_question}"

                    Listen to the attached audio recording of their spoken answer.
                    Their measured eye contact during the session was {eye_contact_percent}% of the time
                    (based on webcam face tracking, where higher is better).

                    First, write out a transcript of what they said.
                    Then give feedback in this exact format:
                    Transcript: (what they said)
                    Score: (a number out of 100, considering both content and eye contact)
                    Eye Contact: (comment on the {eye_contact_percent}% eye contact score, and what it means)
                    Strengths: (2-3 short bullet points)
                    Weaknesses: (2-3 short bullet points, including speaking clarity, pace, filler words if present)
                    Suggestions: (2-3 short bullet points to improve, including body language/eye contact tips)
                    """
                    feedback_response = client.models.generate_content(
                        model="gemini-3.5-flash",
                        contents=[
                            feedback_prompt,
                            types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav")
                        ]
                    )
                    st.subheader("Your full interview feedback")
                    st.metric("Eye Contact Score", f"{eye_contact_percent}%")
                    st.write(feedback_response.text)
                    save_session("Video + Audio", st.session_state.get("exam", ""), selected_question, feedback_response.text, float(eye_contact_percent))
                    st.session_state["history"] = load_sessions()