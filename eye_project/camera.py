import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
import time

class VideoCamera:
    def __init__(self):
        # Open Camera
        self.video = cv2.VideoCapture(0)
        
        # Load Cascades for Face/Eye Detection
        # Ensure these XML files are in your project folder
        self.face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier('haarcascade_eye.xml')
        
        # Load Your Trained Model
        try:
            self.model = load_model('eye_model.h5')
            print("AI Model Loaded Successfully")
        except:
            print("Error: eye_model.h5 not found! Ensure it is in the folder.")
            self.model = None

        # !!! UPDATED CLASS LIST BASED ON YOUR TRAINING !!!
        # 0: Cataract, 1: Diabetic Retinopathy, 2: Glaucoma, 3: Normal
        self.classes = ['Cataract', 'Diabetic Retinopathy', 'Glaucoma', 'Normal']
        
        # App State
        self.prediction = "Align Eye..."
        self.confidence = 0
        self.diagnosis = ""
        self.solution = ""
        self.is_scanning = False
        self.frame_count = 0

    def __del__(self):
        self.video.release()

    def start_scan(self):
        self.is_scanning = True
        self.prediction = "Scanning..."
        self.confidence = 0

    def stop_scan(self):
        self.is_scanning = False

    def get_frame(self):
        success, image = self.video.read()
        if not success: return None

        if self.is_scanning:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            # Detect Faces first to avoid false positives
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                # Region of Interest (ROI) is the face
                roi_gray = gray[y:y+h, x:x+w]
                roi_color = image[y:y+h, x:x+w]
                
                # Detect Eyes inside the face
                eyes = self.eye_cascade.detectMultiScale(roi_gray, 1.1, 10)
                
                for (ex, ey, ew, eh) in eyes:
                    # Draw Green Box around eye
                    cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (0, 255, 0), 2)
                    
                    # RUN AI PREDICTION (Every 10 frames to save speed)
                    if self.frame_count % 10 == 0 and self.model is not None:
                        # 1. Crop Eye
                        eye_img = roi_color[ey:ey+eh, ex:ex+ew]
                        
                        # 2. Preprocess (Resize to 224x224 and Normalize)
                        # MobileNet expects 224x224 input
                        try:
                            eye_img = cv2.resize(eye_img, (224, 224))
                            eye_img = np.expand_dims(eye_img, axis=0)
                            eye_img = eye_img / 255.0 
                            
                            # 3. Predict
                            preds = self.model.predict(eye_img)
                            class_idx = np.argmax(preds)
                            self.confidence = float(np.max(preds)) * 100
                            
                            # 4. Update Result if confidence is acceptable
                            # Threshold set to 60% to avoid random guessing
                            if self.confidence > 60:
                                self.prediction = self.classes[class_idx]
                                self.set_diagnosis(self.prediction)
                            else:
                                self.prediction = "Uncertain"
                        except Exception as e:
                            print(f"Prediction Error: {e}")

            self.frame_count += 1

        ret, jpeg = cv2.imencode('.jpg', image)
        return jpeg.tobytes()

    def set_diagnosis(self, condition):
        if condition == 'Cataract':
            self.diagnosis = "Possible Cataract Detected"
            self.solution = "Lens clouding detected. This is common in aging. Consult an ophthalmologist for surgery evaluation."
        elif condition == 'Diabetic Retinopathy':
            self.diagnosis = "Retinal Damage Signs"
            self.solution = "High blood sugar may be damaging retinal blood vessels. Urgent fundus exam required."
        elif condition == 'Glaucoma':
            self.diagnosis = "Optic Nerve Pressure"
            self.solution = "Possible increased eye pressure. Silent sight thief. Needs immediate eye pressure test."
        elif condition == 'Normal':
            self.diagnosis = "Healthy Eye"
            self.solution = "No visible abnormalities. Maintain regular checkups and good hygiene."
        else:
            self.diagnosis = "Inconclusive"
            self.solution = "Please improve lighting and align camera closer to the eye."