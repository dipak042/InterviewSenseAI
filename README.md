<div align="center">

# 🎙️ InterviewSense AI

### Practice interviews with an AI coach that **listens**, **watches** and **lights up** when you nail it ✨

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-4285F4?logo=google&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)
![Firebase](https://img.shields.io/badge/Firebase-FFCA28?logo=firebase&logoColor=black)
![ESP32](https://img.shields.io/badge/ESP32-E7352C?logo=espressif&logoColor=white)

🤖 Generative AI &nbsp;•&nbsp; 👁️ Computer Vision &nbsp;•&nbsp; 🗣️ Speech Processing &nbsp;•&nbsp; 💡 IoT

</div>

---

## 🌟 What is InterviewSense AI?

Most students never find out how they really come across in an interview. **InterviewSense AI** is a virtual interviewer that gives you instant, honest feedback on **what you say**, **how you say it** and **whether you look at the camera**.

It even has a physical side: an **ESP32 with two LEDs** that reacts to your eye contact in real time.

| 🟢 Green LED | 🟠 Orange LED |
|:---:|:---:|
| Good eye contact, keep going! | Looking away, look back at the camera |

---

## ✨ Features

| | Feature | Details |
|---|---|---|
| 🧠 | **AI interviewer** | Type any job role or exam (*Software Engineer*, *UPSC*, *IELTS*...) and get a fresh set of questions |
| ⌨️ | **Type mode** | Write your answer and get instant feedback |
| 🎤 | **Speak mode** | Record your voice; the AI transcribes it and reviews clarity, pace and filler words (um, uh, like) |
| 📹 | **Live interview mode** | Webcam tracks your eye contact while you answer, and the result is part of your report |
| 📊 | **Scored feedback** | Score out of 100, strengths, weaknesses and practical suggestions |
| 🔐 | **Accounts** | Sign up, log in and reset your password with Firebase Authentication |
| 🗂️ | **Progress history** | Every session is saved to your account with a score trend chart |
| 💡 | **ESP32 indicator** | Green and orange LEDs mirror your live eye contact |

---

## 🛠️ Tech Stack

| Area | Technology |
|------|------------|
| 🖥️ App and UI | Python, Streamlit |
| 🤖 AI | Google Gemini (`google-genai`) for questions, transcription and feedback |
| 👁️ Computer vision | OpenCV (Haar cascade face detection) |
| 📡 Live webcam stream | `streamlit-webrtc`, PyAV |
| ☁️ Auth and database | Firebase Authentication, Cloud Firestore (REST API) |
| 🔌 Hardware | ESP32, 1 green LED, 1 orange LED |
| ⚙️ API (experimental) | FastAPI in `backend/`, prepared for a React front end |

---

## 🧩 Architecture

```mermaid
flowchart LR
    U[👤 User] --> S[🖥️ Streamlit App]
    S -->|questions and feedback| G[🤖 Google Gemini]
    S -->|login| FA[🔐 Firebase Auth]
    S -->|save and load sessions| FS[🗂️ Firestore]
    W[📹 Webcam] -->|frames| CV[👁️ OpenCV]
    CV -->|eye contact %| S
    CV -->|good or not good| E[💡 ESP32 + LEDs]
```

---

## 🔄 How it works

1. 🔑 The user logs in and enters a role or exam.
2. 🧠 Gemini generates interview questions.
3. 🎬 The user answers by typing, speaking or in live video mode.
4. 👁️ In video mode, OpenCV checks every webcam frame to see if the face is turned towards the camera and converts that into an **eye-contact percentage**.
5. 📝 Gemini reviews the answer (and the audio, if recorded) and returns a score, strengths, weaknesses and suggestions.
6. 💾 The session is saved to the user's history in Firestore.
7. 💡 The eye-contact status is sent to the ESP32, which switches the **green** or **orange** LED.

---

## 🔌 Hardware: ESP32 + LEDs

| LED | Meaning | ESP32 pin |
|-----|---------|-----------|
| 🟢 Green | Good eye contact | GPIO `??` |
| 🟠 Orange | Looking away from the camera | GPIO `??` |

**Wiring:** ESP32 pin → resistor (about 220 Ω) → LED (long leg) → LED (short leg) → GND. Repeat for the second LED.

**How the status reaches the ESP32:** `??` *(for example: the app sends an HTTP request to the ESP32's IP address)*

📁 The sketch is in [`esp32/esp32.ino`](esp32/esp32.ino).

> 🔒 Your WiFi name and password are **not** stored in this repository. Open the sketch and enter your own before uploading it.

---

## 🚀 Getting Started

### ✅ Requirements

- 🐍 **Python 3.11** (recommended; the newest Python versions can break OpenCV and NumPy)
- 🔑 A **Gemini API key** from [Google AI Studio](https://aistudio.google.com)
- 🔥 A **Firebase project** with *Email/Password* sign-in and *Firestore* enabled
- 📷 A webcam and a microphone

### 📥 Installation

```bash
# 1. Clone the repository
git clone https://github.com/dipak042/InterviewSenseAI.git
cd InterviewSenseAI

# 2. Create and activate a virtual environment
python3.11 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your keys
cp .env.example .env            # then open .env and fill in the values

# 5. Run the app
streamlit run app.py
```

🌐 Open the link Streamlit prints (usually http://localhost:8501), allow camera and microphone access, create an account and start practicing!

### 🔐 Environment variables

| Variable | Where to get it |
|----------|-----------------|
| `GEMINI_API_KEY` | Google AI Studio |
| `FIREBASE_API_KEY` | Firebase Console → Project settings → Your apps → Web API key |
| `FIREBASE_PROJECT_ID` | Your Firebase project ID (optional, defaults to `interviewsenseai`) |

> ⚠️ In `.env`, write values **without quotes or commas**, for example `GEMINI_API_KEY=abc123`.

---

## 📁 Project Structure

```
InterviewSenseAI/
├── 📄 app.py              # Streamlit app: UI, auth, AI feedback, history, eye tracking
├── 🧪 webcam_test.py      # Standalone live eye-contact test
├── ⚙️ backend/            # FastAPI API (experimental, for a React front end)
├── 💡 esp32/              # ESP32 sketch for the LED indicator
├── 🎨 .streamlit/         # Streamlit theme
├── 📦 requirements.txt
└── 🔑 .env.example        # Template for your API keys
```

---

## 🧯 Troubleshooting

| Problem | Fix |
|---------|-----|
| `cv2` has no attribute `CascadeClassifier` | Use Python 3.11 and `opencv-python==4.10.0.84` |
| `404 model not found` from Gemini | Model names change over time. Set a current model name in `app.py` |
| `503 UNAVAILABLE` | Gemini is temporarily busy. Wait a minute and try again |
| `API key not valid` on sign up | Check `FIREBASE_API_KEY` in `.env` (no quotes, no comma) |
| Camera does not start | Allow camera access for the browser and use `localhost` |

---

## 🛡️ Security

- 🔑 API keys live only in `.env`, which is excluded by `.gitignore` and never committed.
- 🔒 Firestore security rules restrict each user to their own `users/{uid}/sessions` data.

---

## 🗺️ Roadmap

- [x] AI-generated interview questions for any role or exam
- [x] Text, audio and live video answer modes
- [x] Live eye-contact tracking
- [x] Login, sign up and password reset
- [x] Per-user session history with score trend
- [x] ESP32 LED indicator for eye contact
- [ ] 📄 Downloadable PDF performance report
- [ ] 🎯 More precise gaze tracking with facial landmarks
- [ ] 🌍 Multilingual and company-specific interview modes
- [ ] 💎 Polished React interface connected to the FastAPI backend
- [ ] ☁️ Online deployment

---

## 👨‍💻 Author

**Dipak Hrishidas**

🐙 GitHub: [@dipak042](https://github.com/dipak042)

---

<div align="center">

⭐ **If you like this project, give it a star!** ⭐

Made with ❤️ using Python, Gemini and an ESP32

</div>
