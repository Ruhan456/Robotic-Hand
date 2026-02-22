import cv2
import mediapipe as mp

# 1. Setup MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.9, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

# Landmarks for tips and names
tip_ids = [4, 8, 12, 16, 20]
finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]

# Initial state for all 5 fingers (0 = closed)
prev_state = [0, 0, 0, 0, 0]

def main():
    global prev_state
    
    while cap.isOpened():
        success, img = cap.read()
        if not success: break

        img = cv2.flip(img, 1)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)

        if results.multi_hand_landmarks:
            # results.multi_handedness tells us if it's Left or Right
            for hand_index, hand_lms in enumerate(results.multi_hand_landmarks):
                hand_label = results.multi_handedness[hand_index].classification[0].label
                
                lm_list = [lm for lm in hand_lms.landmark]
                current_state = []

                # --- FIXED THUMB LOGIC ---
                # If your thumb is "Open" but says "Closed", we flip the < and > signs.
                if hand_label == "Right":
                    # Changed from > to < 
                    thumb_open = 1 if lm_list[4].x < lm_list[2].x else 0
                else:
                    # Changed from < to >
                    thumb_open = 1 if lm_list[4].x > lm_list[2].x else 0
                current_state.append(thumb_open)


                # --- OTHER FINGERS LOGIC (Y-Axis) ---
                for i in range(1, 5):
                    if lm_list[tip_ids[i]].y < lm_list[tip_ids[i] - 2].y:
                        current_state.append(1) # Open
                    else:
                        current_state.append(0) # Closed

                # --- TERMINAL OUTPUT ---
                for i in range(5):
                    if current_state[i] != prev_state[i]:
                        status = "OPEN" if current_state[i] == 1 else "CLOSED"
                        print(f"[{hand_label}] {finger_names[i]} is now {status}")
                
                prev_state = current_state
                mp_draw.draw_landmarks(img, hand_lms, mp_hands.HAND_CONNECTIONS)

        cv2.imshow("Hand Tracking", img)
        if cv2.waitKey(1) & 0xFF == ord('q') or cv2.getWindowProperty("Hand Tracking", cv2.WND_PROP_VISIBLE) < 1:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
