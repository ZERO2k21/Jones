import cv2
import mediapipe as mp
import threading
import time
import logging

class PostureMonitor:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.running = False
        self.lock = threading.Lock()
        self.current_status = "Unknown"
        self.slouch_score = 0.0
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
        self.pose.close()

    def _monitor_loop(self):
        # Open webcam
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            logging.warning("PostureMonitor: Could not open webcam.")
            with self.lock:
                self.current_status = "Camera Unavailable"
            return

        fail_count = 0
        while self.running:
            success, image = cap.read()
            if not success:
                fail_count += 1
                if fail_count > 10:
                    logging.warning("PostureMonitor: Camera failed repeatedly. Stopping monitor.")
                    with self.lock:
                        self.current_status = "Camera Error"
                    break
                time.sleep(1)
                continue
            fail_count = 0 # Reset on success

            # Process image
            image.flags.writeable = False
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.pose.process(image)

            # Analyze posture
            status = "Good"
            score = 0.0
            
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                
                # Simple Slouch Detection: Nose vs Shoulders Y-coordinate
                nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
                left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
                right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
                
                # Calculate midpoint of shoulders
                shoulder_mid_y = (left_shoulder.y + right_shoulder.y) / 2
                
                # Vertical distance (normalized 0-1)
                # If nose gets closer to shoulders (y increases downwards), user is slouching forward/down
                # This is a heuristic. We need a baseline or just a threshold.
                # Let's assume a threshold for now.
                dist = shoulder_mid_y - nose.y
                
                # Heuristic: If distance decreases significantly, head is dropping/forward
                # Normal sitting might be ~0.2 - 0.3 depending on camera angle
                # Let's say < 0.15 is slouching?
                score = dist
                if dist < 0.15: 
                    status = "Slouching"
                else:
                    status = "Good"

            with self.lock:
                self.current_status = status
                self.slouch_score = score

            # Sleep to save CPU/Battery - we don't need 30fps for posture
            time.sleep(5) 

        cap.release()

    def get_posture_data(self):
        with self.lock:
            return self.current_status, self.slouch_score
