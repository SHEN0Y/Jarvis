import cv2
import numpy as np
from PIL import Image #pillow package
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(BASE_DIR, "samples") # Path for samples already taken
trainer_path = os.path.join(BASE_DIR, "trainer", "trainer.yml")

cascade_path = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
if not os.path.isfile(cascade_path):
    cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")

os.makedirs(path, exist_ok=True)
os.makedirs(os.path.dirname(trainer_path), exist_ok=True)

recognizer = cv2.face.LBPHFaceRecognizer_create() # Local Binary Patterns Histograms
detector = cv2.CascadeClassifier(cascade_path)
#Haar Cascade classifier is an effective object detection approach
if detector.empty():
    sys.exit(f"Could not load Haar cascade: {cascade_path}")


def Images_And_Labels(path): # function to fetch the images and labels

    imagePaths = [
        os.path.join(path, f)
        for f in os.listdir(path)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]
    if not imagePaths:
        sys.exit(
            f"No face samples in {path}. "
            "Run 'Sample generator.py' first and look at the camera until images are saved."
        )

    faceSamples=[]
    ids = []

    for imagePath in imagePaths: # to iterate particular image path

        gray_img = Image.open(imagePath).convert('L') # convert it to grayscale
        img_arr = np.frombuffer(gray_img.tobytes(), dtype=np.uint8).reshape((gray_img.size[1], gray_img.size[0]))

        id = int(os.path.split(imagePath)[-1].split(".")[1])
        faces = detector.detectMultiScale(img_arr)
        # Sample images are already face crops, so train on the whole frame
        # when the detector does not find a face inside them.
        if len(faces) == 0:
            faces = [(0, 0, img_arr.shape[1], img_arr.shape[0])]

        for (x,y,w,h) in faces:
            faceSamples.append(img_arr[y:y+h,x:x+w])
            ids.append(id)

    return faceSamples,ids

print ("Training faces. It will take a few seconds. Wait ...")

faces,ids = Images_And_Labels(path)
if not faces:
    sys.exit(
        f"No faces detected in the images under {path}. "
        "Capture new samples with a clear view of your face."
    )

recognizer.train(faces, np.array(ids))

recognizer.write(trainer_path)  # Save the trained model as trainer.yml

print("Model trained, Now we can recognize your face.")
