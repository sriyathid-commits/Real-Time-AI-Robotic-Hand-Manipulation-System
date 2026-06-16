import cv2
import mediapipe as mp
import math
import serial
import time
import speech_recognition as sr

arduino = serial.Serial('COM3', 9600)
time.sleep(2)

mode = "gesture"

mpHands = mp.solutions.hands
hands = mpHands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mpDraw = mp.solutions.drawing_utils


def get_angle(a, b, c):
    angle = math.degrees(
        math.atan2(c[1]-b[1], c[0]-b[0]) -
        math.atan2(a[1]-b[1], a[0]-b[0])
    )
    return abs(angle)


def send_servo_data(t, f, r, b):
    cmd = f"T:{t} F:{f} R:{r} B:{b}\n"
    arduino.write(cmd.encode())
    print(cmd.strip())


def gesture_mode():

    cap = cv2.VideoCapture(0)

    while True:

        success, img = cap.read()

        if not success:
            continue

        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:

            for handLms in results.multi_hand_landmarks:

                h, w, c = img.shape

                lmList = []

                for lm in handLms.landmark:
                    lmList.append(
                        (int(lm.x*w), int(lm.y*h))
                    )

                thumb_angle = get_angle(
                    lmList[2],
                    lmList[3],
                    lmList[4]
                )

                thumb_angle = max(
                    0,
                    min(180, int(thumb_angle))
                )

                fingers = [8, 12, 16, 20]

                avg = 0

                for tip in fingers:
                    avg += get_angle(
                        lmList[tip-2],
                        lmList[tip-1],
                        lmList[tip]
                    )

                finger_angle = int(avg / 4)

                finger_angle = max(
                    0,
                    min(180, finger_angle)
                )

                x_diff = lmList[0][0] - lmList[9][0]

                rotation = int(
                    (x_diff + 100) * 180 / 200
                )

                rotation = max(
                    0,
                    min(180, rotation)
                )

                y_pos = lmList[0][1]

                bending = int(
                    (y_pos - 100) * 180 / 200
                )

                bending = max(
                    0,
                    min(180, bending)
                )

                send_servo_data(
                    thumb_angle,
                    finger_angle,
                    rotation,
                    bending
                )

                mpDraw.draw_landmarks(
                    img,
                    handLms,
                    mpHands.HAND_CONNECTIONS
                )

        cv2.imshow(
            "Gesture Control - Press V for Voice",
            img
        )

        key = cv2.waitKey(1)

        if key & 0xFF == ord('v'):
            cap.release()
            cv2.destroyAllWindows()
            return


def voice_mode():

    recognizer = sr.Recognizer()

    with sr.Microphone() as source:

        recognizer.adjust_for_ambient_noise(source)

        while True:

            try:

                print("Listening...")

                audio = recognizer.listen(
                    source,
                    timeout=5
                )

                text = recognizer.recognize_google(
                    audio
                ).lower()

                print("Command:", text)

                if "close" in text or "pick" in text:
                    send_servo_data(180, 180, 90, 90)

                elif "open" in text or "release" in text:
                    send_servo_data(0, 0, 90, 90)

                elif "rotate" in text:
                    send_servo_data(90, 90, 180, 90)

                elif "reset" in text:
                    send_servo_data(90, 90, 90, 90)

                elif "gesture" in text:
                    return

            except Exception as e:
                print(e)


def main():

    while True:

        print("\n1. Gesture Mode")
        print("2. Voice Mode")
        print("3. Exit")

        choice = input("Select: ")

        if choice == "1":
            gesture_mode()

        elif choice == "2":
            voice_mode()

        elif choice == "3":
            break


if __name__ == "__main__":
    main()