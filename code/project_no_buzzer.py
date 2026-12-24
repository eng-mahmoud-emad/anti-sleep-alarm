import cv2
import mediapipe as mp
import time
import serial
import pygame
import warnings
from twilio.rest import Client

# ================= TWILIO CONFIGURATION =================
# Values come from the environment so no credentials live in the repository.
# See .env.example for the four variables to set.
import os

account_sid = os.environ.get("TWILIO_ACCOUNT_SID", "")
auth_token = os.environ.get("TWILIO_AUTH_TOKEN", "")
twilio_phone_number = os.environ.get("TWILIO_FROM_NUMBER", "")
emergency_phone_number = os.environ.get("EMERGENCY_PHONE_NUMBER", "")
warnings.filterwarnings("ignore")
# ========================================================

# Initialize pygame mixer for the alarm
pygame.mixer.init()
try:
    pygame.mixer.music.load(r"alarme.mp3")
except Exception as e:
    print("❌ Could not load alarme.mp3:", e)


def init_serial(port_name="COM9"):
    try:
        ser = serial.Serial(port_name, 9600, timeout=0.1, write_timeout=0.1)
        time.sleep(2)
        print(f"✅ Connected to Arduino on {port_name}")
        return ser
    except Exception as e:
        print(f"❌ Serial connection failed: {e}")
        return None


ser = init_serial("COM9")
last_command = None


def send_command(cmd):
    global last_command
    if cmd == last_command:
        return

    if ser is not None and ser.is_open:
        try:
            ser.write(cmd + b'\n')
            last_command = cmd
            print(f"📤 Sent: {cmd}")
        except Exception as e:
            print("Serial Error:", e)


# Initialize MediaPipe
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True
)

cap = cv2.VideoCapture(0)

both_closed_start = None
alarm_on = False
message_sent = False

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]


def eye_ratio(landmarks, eye):
    top = abs(landmarks[eye[1]].y - landmarks[eye[5]].y)
    bottom = abs(landmarks[eye[2]].y - landmarks[eye[4]].y)
    width = abs(landmarks[eye[0]].x - landmarks[eye[3]].x)
    return (top + bottom) / (2.0 * width)


GREEN = mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=1)
RED = mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=1)


def send_emergency_sms():
    try:
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body="🚨 DROWSINESS ALERT! Driver eyes closed for 8 seconds!",
            from_=twilio_phone_number,
            to=emergency_phone_number
        )
        print(f"✅ SMS sent. SID: {message.sid}")
    except Exception as e:
        print(f"❌ SMS failed: {e}")


cv2.namedWindow("Eye Drowsiness Detector")

print("\n=== Drowsiness Detector Running ===")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        for face_landmarks in results.multi_face_landmarks:
            landmarks = face_landmarks.landmark

            left_ratio = eye_ratio(landmarks, LEFT_EYE)
            right_ratio = eye_ratio(landmarks, RIGHT_EYE)

            left_closed = left_ratio < 0.18
            right_closed = right_ratio < 0.18

            left_eye_color = RED if left_closed else GREEN
            right_eye_color = RED if right_closed else GREEN

            mp_drawing.draw_landmarks(frame, face_landmarks,
                                     mp_face_mesh.FACEMESH_LEFT_EYE, None, left_eye_color)
            mp_drawing.draw_landmarks(frame, face_landmarks,
                                     mp_face_mesh.FACEMESH_RIGHT_EYE, None, right_eye_color)

            both_closed = left_closed and right_closed

            if both_closed:
                if both_closed_start is None:
                    both_closed_start = time.time()
                    message_sent = False
                    print("Both eyes closed – timer started.")

                elapsed = time.time() - both_closed_start

                if 4 < elapsed <= 8:
                    send_command(b'A')

                    if not alarm_on:
                        pygame.mixer.music.play(-1)
                        alarm_on = True

                elif elapsed >= 10.15:
                    send_command(b'S')

                    # stop buzzer after 9 sec
                    if alarm_on:
                        pygame.mixer.music.stop()
                        alarm_on = False
                        print("🔕 Alarm stopped after 9 seconds.")

                    if not message_sent:
                        send_emergency_sms()
                        message_sent = True

                if elapsed > 4:
                    cv2.putText(frame, "DROWSY!", (50, 100),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)

            else:
                # ===== EYES OPEN =====
                both_closed_start = None

                # ✅ ALWAYS send R when eyes are open
                send_command(b'R')

                if alarm_on:
                    alarm_on = False
                    pygame.mixer.music.stop()
                    print("✅ Alarm stopped.")

    cv2.imshow("Eye Drowsiness Detector", frame)

    if cv2.getWindowProperty("Eye Drowsiness Detector", cv2.WND_PROP_VISIBLE) < 1:
        break
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
pygame.mixer.quit()

if ser is not None and ser.is_open:
    ser.close()
    print("Serial closed.")