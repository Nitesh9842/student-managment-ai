import numpy as np

class ConfusionDetector:
    def __init__(self):
        # Eyebrow landmarks
        self.LEFT_EYEBROW = [70, 63, 105, 66, 107]
        self.RIGHT_EYEBROW = [336, 296, 334, 293, 300]
        # Eye landmarks
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        # Mouth landmarks
        self.MOUTH_OUTER = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291]
        self.MOUTH_INNER = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]
        
        # Thresholds
        self.EYEBROW_FURROW_THRESHOLD = 0.025
        self.EYE_SQUINT_THRESHOLD = 0.015
        self.HEAD_TILT_THRESHOLD = 0.03
        self.SMILE_THRESHOLD = 0.02
    
    def detect(self, face_landmarks):
        """
        Detect confusion based on facial expressions using multiple indicators
        Returns: True if confused, False otherwise
        """
        try:
            # Calculate multiple confusion indicators
            eyebrow_furrow = self.calculate_eyebrow_furrow(face_landmarks)
            eye_squint = self.calculate_eye_squint(face_landmarks)
            head_tilt = self.calculate_head_tilt(face_landmarks)
            smile_score = self.calculate_smile(face_landmarks)
            
            # Confusion logic: furrowed brows + squinted eyes + no smile + slight head tilt
            is_furrowed = eyebrow_furrow < self.EYEBROW_FURROW_THRESHOLD
            is_squinting = eye_squint < self.EYE_SQUINT_THRESHOLD
            not_smiling = smile_score < self.SMILE_THRESHOLD
            is_tilted = abs(head_tilt) > self.HEAD_TILT_THRESHOLD
            
            # Need at least 2 out of 4 indicators for confusion
            confusion_indicators = sum([is_furrowed, is_squinting, not_smiling, is_tilted])
            is_confused = confusion_indicators >= 2
            
            return is_confused
            
        except Exception as e:
            print(f"Confusion detection error: {e}")
            return False
    
    def calculate_eyebrow_furrow(self, face_landmarks):
        """
        Calculate distance between eyebrows (closer = more furrowed)
        Returns: normalized distance between eyebrow centers
        """
        try:
            left_eyebrow_center = np.mean([
                [face_landmarks.landmark[i].x, face_landmarks.landmark[i].y] 
                for i in self.LEFT_EYEBROW
            ], axis=0)
            
            right_eyebrow_center = np.mean([
                [face_landmarks.landmark[i].x, face_landmarks.landmark[i].y] 
                for i in self.RIGHT_EYEBROW
            ], axis=0)
            
            distance = np.linalg.norm(left_eyebrow_center - right_eyebrow_center)
            return distance
        except Exception as e:
            print(f"Eyebrow furrow calculation error: {e}")
            return 0.1
    
    def calculate_eye_squint(self, face_landmarks):
        """
        Calculate eye openness (lower = more squinted)
        Returns: normalized eye height
        """
        try:
            # Left eye height
            left_eye_top = face_landmarks.landmark[159].y
            left_eye_bottom = face_landmarks.landmark[145].y
            left_eye_height = abs(left_eye_bottom - left_eye_top)
            
            # Right eye height
            right_eye_top = face_landmarks.landmark[386].y
            right_eye_bottom = face_landmarks.landmark[374].y
            right_eye_height = abs(right_eye_bottom - right_eye_top)
            
            avg_eye_height = (left_eye_height + right_eye_height) / 2
            return avg_eye_height
        except Exception as e:
            print(f"Eye squint calculation error: {e}")
            return 0.02
    
    def calculate_head_tilt(self, face_landmarks):
        """
        Calculate head tilt angle based on eye alignment
        Returns: tilt angle in radians
        """
        try:
            # Get outer eye corners
            left_eye = face_landmarks.landmark[33]
            right_eye = face_landmarks.landmark[263]
            
            # Calculate angle
            dx = right_eye.x - left_eye.x
            dy = right_eye.y - left_eye.y
            angle = np.arctan2(dy, dx)
            
            return angle
        except Exception as e:
            print(f"Head tilt calculation error: {e}")
            return 0
    
    def calculate_smile(self, face_landmarks):
        """
        Calculate smile intensity based on mouth corner elevation and width
        Returns: smile score (higher = more smiling)
        """
        try:
            # Get mouth corners
            mouth_left = face_landmarks.landmark[61]
            mouth_right = face_landmarks.landmark[291]
            
            # Get mouth vertical landmarks
            mouth_top = face_landmarks.landmark[0]
            mouth_bottom = face_landmarks.landmark[17]
            
            # Calculate mouth width and height
            mouth_width = abs(mouth_right.x - mouth_left.x)
            mouth_height = abs(mouth_bottom.y - mouth_top.y)
            
            # Smile ratio: wider mouth relative to height indicates smile
            if mouth_height > 0:
                smile_ratio = mouth_width / mouth_height
            else:
                smile_ratio = 0
            
            # Also check if corners are elevated (classic smile indicator)
            mouth_center_y = (mouth_top.y + mouth_bottom.y) / 2
            corner_elevation = mouth_center_y - ((mouth_left.y + mouth_right.y) / 2)
            
            # Combined smile score
            smile_score = (smile_ratio * 0.01) + (corner_elevation * 10)
            
            return max(0, smile_score)
        except Exception as e:
            print(f"Smile calculation error: {e}")
            return 0
