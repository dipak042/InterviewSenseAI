import streamlit as st
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
import cv2
import av

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

class EyeContactProcessor(VideoProcessorBase):
    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 5)

        h, w = img.shape[:2]
        center_x, center_y = w / 2, h / 2

        status = "No face detected"
        color = (0, 0, 255)  # red

        if len(faces) > 0:
            (x, y, fw, fh) = max(faces, key=lambda f: f[2] * f[3])
            face_cx, face_cy = x + fw / 2, y + fh / 2

            offset_x = abs(face_cx - center_x) / w
            offset_y = abs(face_cy - center_y) / h

            if offset_x < 0.15 and offset_y < 0.15:
                status = "Good eye contact"
                color = (0, 255, 0)  # green
            else:
                status = "Looking away"
                color = (0, 165, 255)  # orange

            cv2.rectangle(img, (x, y), (x + fw, y + fh), color, 2)

        cv2.putText(img, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        return av.VideoFrame.from_ndarray(img, format="bgr24")

st.title("Live Eye Contact Test")
st.write("Click START below, allow camera access, and see live face + eye-contact detection.")

webrtc_streamer(key="eye-contact-test", video_processor_factory=EyeContactProcessor)