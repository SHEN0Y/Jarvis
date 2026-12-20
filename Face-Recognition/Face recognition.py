import cv2
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

recognizer = cv2.face.LBPHFaceRecognizer_create() # Local Binary Patterns Histograms
trainer_path = os.path.join(BASE_DIR, "trainer", "trainer.yml")
if not os.path.isfile(trainer_path):
    sys.exit(f"Trained model not found: {trainer_path}. Run 'Model Trainer.py' after capturing samples.")
recognizer.read(trainer_path)   #load trained model
cascadePath = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
if not os.path.isfile(cascadePath):
    cascadePath = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
faceCascade = cv2.CascadeClassifier(cascadePath) #initializing haar cascade for object detection approach

font = cv2.FONT_HERSHEY_SIMPLEX #denotes the font type


names = {}
names_path = os.path.join(BASE_DIR, "names.json")
if os.path.isfile(names_path):
    with open(names_path, encoding="utf-8") as names_file:
        names = {int(key): value for key, value in json.load(names_file).items()}


cam = cv2.VideoCapture(0, cv2.CAP_DSHOW) #cv2.CAP_DSHOW to remove warning
if not cam.isOpened():
    cam = cv2.VideoCapture(0)
if not cam.isOpened():
    sys.exit("Could not open the camera.")
cam.set(3, 640) # set video FrameWidht
cam.set(4, 480) # set video FrameHeight

# Define min window size to be recognized as a face
minW = 0.1*cam.get(3)
minH = 0.1*cam.get(4)

# flag = True

while True:

    ret, img =cam.read() #read the frames using the above created object
    if not ret:
        break

    converted_image = cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)  #The function converts an input image from one color space to another

    faces = faceCascade.detectMultiScale( 
        converted_image,
        scaleFactor = 1.2,
        minNeighbors = 5,
        minSize = (int(minW), int(minH)),
       )

    for(x,y,w,h) in faces:

        cv2.rectangle(img, (x,y), (x+w,y+h), (0,255,0), 2) #used to draw a rectangle on any image

        id, accuracy = recognizer.predict(converted_image[y:y+h,x:x+w]) #to predict on every single image

        # Check if accuracy is less them 100 ==> "0" is perfect match 
        if (accuracy < 70):
            id = names.get(id, f"user {id}")
            accuracy = "  {0}%".format(round(max(0, 100 - accuracy)))

        else:
            id = "unknown"
            accuracy = "  {0}%".format(round(100 - accuracy))
        
        cv2.putText(img, str(id), (x+5,y-5), font, 1, (255,255,255), 2)
        cv2.putText(img, str(accuracy), (x+5,y+h-5), font, 1, (255,255,0), 1)  
    
    cv2.imshow('camera',img) 

    k = cv2.waitKey(10) & 0xff # Press 'ESC' for exiting video
    if k == 27:
        break

# Do a bit of cleanup
print("Thanks for using this program, have a good day.")
cam.release()
cv2.destroyAllWindows()
