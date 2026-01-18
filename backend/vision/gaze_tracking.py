import numpy as np

class GazeTracker:
    def __init__(self):
        # Eye landmark indices for MediaPipe Face Mesh
        self.LEFT_EYE = [33, 133, 160, 159, 158, 144, 145, 153]
        self.RIGHT_EYE = [362, 263, 387, 386, 385, 373, 374, 380]
        self.LEFT_IRIS = [468, 469, 470, 471, 472]
        self.RIGHT_IRIS = [473, 474, 475, 476, 477]
        
        # Thresholds
        self.HORIZONTAL_THRESHOLD = 0.5
        self.VERTICAL_THRESHOLD = 0.3
    
    def track(self, face_landmarks, frame_shape):
        """
        Track gaze direction based on iris position
        Returns: "Center", "Left", "Right", "Up", or "Down"
        """
        try:
            h, w = frame_shape[:2]
            
            # Get left iris center
            left_iris_points = []
            for idx in self.LEFT_IRIS:
                landmark = face_landmarks.landmark[idx]
                left_iris_points.append([landmark.x * w, landmark.y * h])
            left_iris_center = np.mean(left_iris_points, axis=0)
            
            # Get right iris center
            right_iris_points = []
            for idx in self.RIGHT_IRIS:
                landmark = face_landmarks.landmark[idx]
                right_iris_points.append([landmark.x * w, landmark.y * h])
            right_iris_center = np.mean(right_iris_points, axis=0)
            
            # Average iris center
            avg_iris_center = np.mean([left_iris_center, right_iris_center], axis=0)
            
            # Get eye boundaries
            left_eye_left = face_landmarks.landmark[33]
            left_eye_right = face_landmarks.landmark[133]
            left_eye_top = face_landmarks.landmark[159]
            left_eye_bottom = face_landmarks.landmark[145]
            
            # Calculate eye center
            eye_center_x = ((left_eye_left.x + left_eye_right.x) / 2) * w
            eye_center_y = ((left_eye_top.y + left_eye_bottom.y) / 2) * h
            
            # Calculate horizontal and vertical ratios
            iris_x_ratio = (left_iris_center[0] - eye_center_x) / (w * 0.02)
            iris_y_ratio = (left_iris_center[1] - eye_center_y) / (h * 0.02)
            
            # Determine gaze direction (prioritize more extreme movements)
            if abs(iris_y_ratio) > self.VERTICAL_THRESHOLD:
                if iris_y_ratio < -self.VERTICAL_THRESHOLD:
                    return "Up"
                else:
                    return "Down"
            elif abs(iris_x_ratio) > self.HORIZONTAL_THRESHOLD:
                if iris_x_ratio < -self.HORIZONTAL_THRESHOLD:
                    return "Left"
                else:
                    return "Right"
            else:
                return "Center"
                
        except Exception as e:
            print(f"Gaze tracking error: {e}")
            return "Center"
