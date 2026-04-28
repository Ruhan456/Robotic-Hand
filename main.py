import cv2
import mediapipe as mp
import math

# ------------------ SETUP MEDIAPIPE ------------------ #
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Landmarks for tips
tip_ids = [4, 8, 12, 16, 20]
finger_names = ["Thumb", "Index", "Middle", "Ring", "Pinky"]

prev_state = [0, 0, 0, 0, 0]
prev_roll = None


def main():
    global prev_state
    global prev_roll

    # Force Windows camera backend
    #cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Camera failed to open")
        return
    else:
        print("✅ Camera opened successfully")

    while True:
        success, img = cap.read()
        if not success:
            print("❌ Failed to read frame")
            break

        img = cv2.flip(img, 1)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        results = hands.process(img_rgb)

        if results.multi_hand_landmarks:
            for hand_index, hand_lms in enumerate(results.multi_hand_landmarks):

                hand_label = results.multi_handedness[hand_index].classification[0].label

                lm_list = [lm for lm in hand_lms.landmark]
                current_state = []

                # -------- THUMB LOGIC -------- #
                if hand_label == "Right":
                    thumb_open = 1 if lm_list[4].x < lm_list[2].x else 0
                else:
                    thumb_open = 1 if lm_list[4].x > lm_list[2].x else 0

                current_state.append(thumb_open)

                # -------- OTHER FINGERS -------- #
                for i in range(1, 5):
                    if lm_list[tip_ids[i]].y < lm_list[tip_ids[i] - 2].y:
                        current_state.append(1)
                    else:
                        current_state.append(0)

                # -------- WRIST ROLL DETECTION -------- #
                index_mcp = lm_list[5]
                pinky_mcp = lm_list[17]

                dx = pinky_mcp.x - index_mcp.x
                dy = pinky_mcp.y - index_mcp.y

                roll = math.degrees(math.atan2(dy, dx))

                ROLL_THRESHOLD = 10  # degrees

                if prev_roll is None or abs(roll - prev_roll) > ROLL_THRESHOLD:
                    print(f"[{hand_label}] Wrist Roll: {roll:.2f}°")
                    prev_roll = roll #wsg

                # -------- STATE CHANGE PRINT -------- #
                for i in range(5):
                    if current_state[i] != prev_state[i]:
                        status = "OPEN" if current_state[i] == 1 else "CLOSED"
                        print(f"[{hand_label}] {finger_names[i]} is now {status}")

                prev_state = current_state

                # Draw landmarks
                mp_draw.draw_landmarks(
                    img,
                    hand_lms,
                    mp_hands.HAND_CONNECTIONS
                )

        cv2.imshow("Hand Tracking", img)

        # Press Q to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
