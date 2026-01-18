from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import json
import cv2
import numpy as np
import base64
from vision.face_detection import FaceDetector
from vision.gaze_tracking import GazeTracker
from vision.confusion_logic import ConfusionDetector
from database import Database
import time
import logging
from typing import Dict, Set, Optional
from datetime import datetime
import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Student Monitoring System", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
face_detector = FaceDetector()
gaze_tracker = GazeTracker()
confusion_detector = ConfusionDetector()
database = Database(config.DATABASE_PATH)


class StudentSession:
    """Manages individual student session data"""
    def __init__(self, student_id: str, websocket: WebSocket):
        self.student_id = student_id
        self.websocket = websocket
        self.session_id = database.create_session(student_id)
        self.last_gaze_away_time: float | None = None
        self.last_emotion = "Unknown"
        self.start_time = time.time()
        logger.info(f"Created session {self.session_id} for student {student_id}")
    
    def end(self):
        """End the session and save analytics"""
        database.end_session(self.session_id)
        duration = time.time() - self.start_time
        logger.info(f"Ended session {self.session_id} after {duration:.1f} seconds")


# Connection management
teacher_connections: Set[WebSocket] = set()
student_sessions: Dict[str, StudentSession] = {}


@app.websocket("/ws/student/{student_id}")
async def student_endpoint(websocket: WebSocket, student_id: str):
    """
    WebSocket endpoint for student video streaming
    Enhanced with session management and database logging
    """
    await websocket.accept()
    logger.info(f"Student {student_id} connected")
    
    session = StudentSession(student_id, websocket)
    student_sessions[student_id] = session
    
    try:
        while True:
            try:
                # Receive frame data
                data = await websocket.receive_text()
                frame_data = json.loads(data)
                
                # Decode frame
                img_data = base64.b64decode(frame_data['frame'].split(',')[1])
                nparr = np.frombuffer(img_data, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if frame is None:
                    logger.warning(f"Failed to decode frame for student {student_id}")
                    continue
                
                timestamp = int(time.time() * 1000)
                
                # Process frame
                result = await process_frame(frame, session, timestamp)
                
                # Log to database
                database.log_event(session.session_id, student_id, result)
                
                # Send result to student
                await websocket.send_json(result)
                
                # Broadcast to all teachers
                await broadcast_to_teachers(result)
                
            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error for student {student_id}: {e}")
                continue
            except Exception as e:
                logger.error(f"Error processing frame for student {student_id}: {e}")
                continue
                
    except WebSocketDisconnect:
        logger.info(f"Student {student_id} disconnected")
    finally:
        # Clean up session
        if student_id in student_sessions:
            session.end()
            del student_sessions[student_id]


async def process_frame(frame, session: StudentSession, timestamp: int) -> dict:
    """
    Process a single frame and extract monitoring data
    """
    try:
        detection_result = face_detector.detect(frame)
        
        proctor_status = "OK"
        emotion = "Focused"
        gaze_direction = "Center"
        
        # Check face detection
        if detection_result is None or len(detection_result) == 0:
            proctor_status = "Alert: No Face Detected"
            emotion = "Unknown"
            gaze_direction = "Unknown"
            
        elif len(detection_result) > 1:
            proctor_status = "Alert: Multiple Faces Detected"
            emotion = "Unknown"
            gaze_direction = "Unknown"
            
        else:
            # Single face detected - proceed with analysis
            face_landmarks = detection_result[0]
            
            # Track gaze
            gaze_direction = gaze_tracker.track(face_landmarks, frame.shape)
            
            # Check if looking away for too long
            if gaze_direction != "Center":
                if session.last_gaze_away_time is None:
                    session.last_gaze_away_time = time.time()
                elif time.time() - session.last_gaze_away_time > config.GAZE_AWAY_THRESHOLD:
                    proctor_status = f"Alert: Looking {gaze_direction}"
            else:
                session.last_gaze_away_time = None
            
            # Detect confusion
            is_confused = confusion_detector.detect(face_landmarks)
            
            if is_confused:
                emotion = "Confused"
            else:
                # Check for smile
                mouth_smile = confusion_detector.calculate_smile(face_landmarks)
                if mouth_smile > config.SMILE_THRESHOLD:
                    emotion = "Happy"
                else:
                    emotion = "Focused"
        
        session.last_emotion = emotion
        
        return {
            "timestamp": timestamp,
            "student_id": session.student_id,
            "emotion": emotion,
            "proctor_status": proctor_status,
            "gaze_direction": gaze_direction
        }
        
    except Exception as e:
        logger.error(f"Frame processing error: {e}")
        return {
            "timestamp": timestamp,
            "student_id": session.student_id,
            "emotion": "Error",
            "proctor_status": "Error: Processing Failed",
            "gaze_direction": "Unknown"
        }


async def broadcast_to_teachers(data: dict):
    """Broadcast monitoring data to all connected teachers"""
    disconnected = set()
    for teacher_ws in teacher_connections:
        try:
            await teacher_ws.send_json(data)
        except Exception as e:
            logger.warning(f"Failed to send to teacher: {e}")
            disconnected.add(teacher_ws)
    
    # Remove disconnected teachers
    for ws in disconnected:
        teacher_connections.discard(ws)


@app.websocket("/ws/teacher")
async def teacher_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for teacher dashboard
    Receives real-time monitoring data from all students
    """
    await websocket.accept()
    teacher_connections.add(websocket)
    logger.info(f"Teacher connected. Total teachers: {len(teacher_connections)}")
    
    try:
        # Send current active students
        active_students = [
            {
                "student_id": student_id,
                "emotion": session.last_emotion,
                "duration": int(time.time() - session.start_time)
            }
            for student_id, session in student_sessions.items()
        ]
        await websocket.send_json({
            "type": "active_students",
            "students": active_students
        })
        
        # Keep connection alive
        while True:
            await websocket.receive_text()
            
    except WebSocketDisconnect:
        logger.info("Teacher disconnected")
    finally:
        teacher_connections.discard(websocket)


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "status": "Student Monitoring System Running",
        "version": "2.0",
        "active_students": len(student_sessions),
        "active_teachers": len(teacher_connections),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/sessions")
async def get_sessions(student_id: str | None = None, limit: int = 10):
    """Get recent sessions"""
    try:
        sessions = database.get_recent_sessions(student_id, limit)
        return {"sessions": sessions}
    except Exception as e:
        logger.error(f"Error fetching sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analytics/{session_id}")
async def get_analytics(session_id: int):
    """Get analytics for a specific session"""
    try:
        analytics = database.get_session_analytics(session_id)
        if analytics is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return analytics
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "components": {
            "face_detector": "ok",
            "gaze_tracker": "ok",
            "confusion_detector": "ok",
            "database": "ok"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.HOST, port=config.PORT)

