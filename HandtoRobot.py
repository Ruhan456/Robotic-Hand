import cv2
import mediapipe as mp
import serial
import time

# ===== SERIAL CONNECTION =====
ser = serial.Serial('/dev/ttyUSB0', 115200)
time.sleep(2)  # wait for ESP32 reset

# 1. Setup MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.9, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

tip_ids = [4, 8, 12, 16, 20]
finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]
prev_state = [0,0,0,0,0]

def main():
    global prev_state

    while cap.isOpened():
        success, img = cap.read()
        if not success: break

        img = cv2.flip(img, 1)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)

        if results.multi_hand_landmarks:
            for hand_index, hand_lms in enumerate(results.multi_hand_landmarks):

                hand_label = results.multi_handedness[hand_index].classification[0].label
                lm_list = [lm for lm in hand_lms.landmark]
                current_state = []

                # THUMB
                if hand_label == "Right":
                    thumb_open = 1 if lm_list[4].x < lm_list[2].x else 0
                else:
                    thumb_open = 1 if lm_list[4].x > lm_list[2].x else 0
                current_state.append(thumb_open)

                # OTHER FINGERS
                for i in range(1,5):
                    if lm_list[tip_ids[i]].y < lm_list[tip_ids[i]-2].y:
                        current_state.append(1)
                    else:
                        current_state.append(0)

                # ===== SEND SERIAL IF CHANGED =====
                if current_state != prev_state:
                    data = ",".join(map(str,current_state)) + "\n"
                    ser.write(data.encode())
                    print("Sent:", data.strip())

                prev_state = current_state
                mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)

        cv2.imshow("Hand Tracking", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    ser.close()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
