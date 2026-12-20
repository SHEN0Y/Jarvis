import os
import shutil

import cv2

try:
    import pytesseract
except ImportError:
    pytesseract = None


def _tesseract_command():
    found = shutil.which("tesseract")
    if found:
        return found
    default = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.isfile(default):
        return default
    return None


def OCR():
    if pytesseract is None:
        print("pytesseract is not installed.")
        return

    command = _tesseract_command()
    if not command:
        print("Tesseract OCR is not installed. Install it from https://github.com/tesseract-ocr/tesseract")
        return
    pytesseract.pytesseract.tesseract_cmd = command

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Could not open the camera.")
        return

    cap.set(3, 640)
    cap.set(4, 480)
    cap.set(10, 180)

    while True:
        success, img = cap.read()
        if not success:
            break
        imgT = img.copy()
        text_recognized = pytesseract.image_to_string(img, lang="eng")
        text_recognized = text_recognized.replace("\n\x0c", "").strip()
        print(text_recognized)
        shown = text_recognized.replace("\n", " ")[:80]
        cv2.putText(imgT, shown, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2, cv2.LINE_AA)
        cv2.imshow("Image", imgT)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    OCR()
