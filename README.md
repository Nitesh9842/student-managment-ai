# Student Monitoring System v2.0

A comprehensive real-time web application that monitors student engagement and behavior during online sessions using computer vision and AI. Now with **multi-student support**, **database persistence**, and **advanced analytics**!

## 🆕 What's New in v2.0

- **Multi-Student Support**: Monitor multiple students simultaneously
- **Student ID Tracking**: Unique identification for each student
- **Database Persistence**: SQLite database stores all monitoring data
- **Session Analytics**: Comprehensive engagement scoring and statistics
- **Improved Gaze Tracking**: Now detects Up/Down in addition to Left/Right
- **Enhanced Confusion Detection**: More accurate facial expression analysis
- **Better Error Handling**: Robust logging and error recovery
- **Improved UI**: Enhanced student and teacher dashboards
- **REST API**: Access session data and analytics programmatically

## 📋 Overview

This system captures student webcam video, analyzes their behavior in real-time, and displays live engagement and proctoring status on a teacher dashboard. Built with FastAPI, WebSockets, MediaPipe, and vanilla JavaScript.

## 🏗️ Architecture

### Backend (Python)
- **Framework**: FastAPI with WebSocket support
- **Vision Processing**: MediaPipe Face Mesh + OpenCV
- **Database**: SQLite for session and analytics storage
- **Communication**: Real-time bidirectional WebSocket connections
- **Logging**: Comprehensive logging system

### Frontend
- **Student Side**: HTML5 webcam capture → WebSocket → Backend
- **Teacher Side**: Live dashboard displaying engagement and proctoring status for all students

### Data Flow
```
Student Webcam → Frame Capture → WebSocket → Backend Vision Processing → 
Analysis Results → [Database Storage] → Teacher Dashboard
```

## ✨ Features

### Proctoring Logic
- **Face Detection**: Detects 0, 1, or multiple faces
  - No face detected → Proctor Alert
  - Multiple faces → Proctor Alert
  - One face → OK

- **Gaze Tracking**: Monitors eye direction in all directions
  - Looks away (left/right/up/down) for >4 seconds → Proctor Alert
  - Looking at screen → OK

### Engagement Detection
Classifies students into 3 states:
- **Focused**: Neutral expression, looking at screen
- **Happy**: Smiling, positive engagement
- **Confused**: Detected through advanced rule-based logic

### Database Features
- Session tracking with start/end times
- Real-time event logging
- Automatic analytics generation
- Engagement score calculation (0-100)
- Historical session retrieval

## 🧠 Confusion Detection Logic

The confusion detector uses **rule-based logic** with MediaPipe face landmarks:

### Key Indicators:
1. **Eyebrow Furrow**: Distance between eyebrow centers < 0.025
   - Measures the space between left and right eyebrow landmarks
   - Closer eyebrows = furrowed brow

2. **Eye Squint**: Eye opening < 0.015
   - Calculates vertical eye height
   - Smaller opening = squinting (concentration/confusion)

3. **Head Tilt**: Deviation > 0.03 radians
   - Measures horizontal alignment of eyes
   - Slight tilt often accompanies confusion

4. **No Smile**: Mouth corners not elevated
   - Calculates smile ratio and corner elevation
   - Absence of smile supports confusion state

### Logic:
```python
# Requires at least 2 out of 4 indicators
confusion_indicators = [eyebrow_furrow, eye_squint, no_smile, head_tilt]
is_confused = (count(indicators) >= 2)
```

This approach is:
- **Explainable**: Clear mathematical thresholds
- **Fast**: No deep learning model required
- **Tunable**: Easy to adjust thresholds in config.py
- **Robust**: Multiple indicators reduce false positives

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Webcam
- Modern web browser (Chrome, Firefox, Edge recommended)

### Quick Start (Windows)

1. **Clone or download** this repository

2. **Create virtual environment**:
```bash
python -m venv .venv
```

3. **Activate virtual environment**:
```bash
.venv\Scripts\activate
```

4. **Install dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

5. **Start the backend server** (Easy way):
```bash
# From project root
start_backend.bat
```

Or manually:
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Server will start at `http://localhost:8000`

6. **Open Student Interface** (Easy way):
```bash
# From project root
start_student.bat
```

Or manually open: `frontend-student/index.html` in your browser

7. **Open Teacher Dashboard** (Easy way):
```bash
# From project root
start_teacher.bat
```

Or manually open: `frontend-teacher/index.html` in your browser

### Quick Start (Linux/Mac)

1. **Create virtual environment**:
```bash
python3 -m venv .venv
```

2. **Activate and install**:
```bash
source .venv/bin/activate
cd backend
pip install -r requirements.txt
```

3. **Start backend**:
```bash
chmod +x ../start_backend.sh
../start_backend.sh
```

4. **Open frontends**:
```bash
# Student interface
open frontend-student/index.html

# Teacher dashboard
open frontend-teacher/index.html
```

## 📖 Usage Guide

### For Students

1. **Open the student interface** in your browser
2. **Enter your Student ID** (e.g., "STU001", "John_Doe", etc.)
3. **Click "Start Session"**
4. **Allow webcam access** when prompted
5. Your engagement and proctoring status will be monitored in real-time
6. **Click "Stop Session"** when done

### For Teachers

1. **Ensure backend server is running**
2. **Open the teacher dashboard** in your browser
3. You'll see:
   - **Active Students**: Cards showing each student's current status
   - **Statistics**: Total active students, focused count, confused count, alerts
   - **Activity Timeline**: Real-time feed of all student events
4. **Monitor students** as they join and their states change
5. **Alerts** are highlighted in red when students need attention

## 🔧 Configuration

Edit `backend/config.py` to customize:

```python
# Server settings
HOST = "0.0.0.0"
PORT = 8000

# Detection thresholds
GAZE_AWAY_THRESHOLD = 4  # seconds before alert
GAZE_HORIZONTAL_THRESHOLD = 0.5
GAZE_VERTICAL_THRESHOLD = 0.3

# Confusion thresholds
EYEBROW_RAISE_THRESHOLD = 0.015
EYE_SQUINT_THRESHOLD = 0.15
SMILE_THRESHOLD = 0.02

# Frame processing
FRAME_PROCESS_INTERVAL = 0.4  # seconds (400ms)

# Database
DATABASE_PATH = "monitoring_data.db"
```

## 🔌 API Endpoints

### WebSocket Endpoints

- `ws://localhost:8000/ws/student/{student_id}` - Student video stream
- `ws://localhost:8000/ws/teacher` - Teacher monitoring feed

### REST API Endpoints

- `GET /` - System status and statistics
- `GET /api/sessions?student_id={id}&limit={n}` - Get recent sessions
- `GET /api/analytics/{session_id}` - Get session analytics
- `GET /api/health` - Health check

### Example: Get Session Analytics

```bash
curl http://localhost:8000/api/analytics/1
```

Response:
```json
{
  "session_id": 1,
  "student_id": "STU001",
  "total_duration": 1200,
  "focused_count": 180,
  "happy_count": 45,
  "confused_count": 15,
  "alert_count": 3,
  "engagement_score": 85.5
}
```

## 📊 Database Schema

### Tables

**sessions**
- id, student_id, start_time, end_time, status

**monitoring_events**
- id, session_id, student_id, timestamp, emotion, proctor_status, gaze_direction, is_alert

**session_analytics**
- id, session_id, student_id, total_duration, focused_count, happy_count, confused_count, alert_count, engagement_score

## 🐛 Troubleshooting

### Backend won't start
- Check Python version: `python --version` (need 3.8+)
- Verify virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check logs in `student_monitoring.log`

### Webcam not working
- Grant browser permission for camera access
- Check if camera is in use by another application
- Try a different browser
- Check browser console for errors (F12)

### Connection errors
- Ensure backend server is running
- Check firewall settings
- Verify correct URL (ws://localhost:8000)
- Check network connectivity

### Detection issues
- Ensure good lighting
- Face camera directly
- Remove glasses if gaze tracking is inaccurate
- Adjust thresholds in config.py

## 📁 Project Structure

```
student-monitoring-system/
│
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database operations
│   ├── requirements.txt       # Python dependencies
│   └── vision/
│       ├── __init__.py
│       ├── face_detection.py  # MediaPipe face detection
│       ├── gaze_tracking.py   # Eye gaze analysis
│       └── confusion_logic.py # Confusion detection
│
├── frontend-student/
│   └── index.html            # Student interface
│
├── frontend-teacher/
│   └── index.html            # Teacher dashboard
│
├── start_backend.bat         # Windows backend launcher
├── start_backend.sh          # Linux/Mac backend launcher
├── start_student.bat         # Windows student launcher
├── start_teacher.bat         # Windows teacher launcher
├── monitoring_data.db        # SQLite database (created on first run)
├── student_monitoring.log    # Application logs
└── README.md                 # This file
```

## 🔒 Privacy & Security

- **Local Processing**: All video processing happens locally
- **No Cloud Storage**: Videos are never stored or transmitted to cloud
- **Session Data**: Only metadata (emotions, timestamps) stored in local database
- **CORS Enabled**: Configure CORS in production for security

## 🚀 Future Enhancements

- [ ] Real-time video streaming to teacher dashboard
- [ ] Advanced analytics dashboard with charts
- [ ] Email/SMS alerts for teachers
- [ ] Attendance tracking integration
- [ ] Export reports to PDF/Excel
- [ ] Multi-language support
- [ ] Mobile app for students
- [ ] Machine learning model for emotion detection
- [ ] Integration with LMS platforms

## 📝 License

This project is for educational purposes. Feel free to modify and enhance!

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 👨‍💻 Support

For issues or questions:
1. Check troubleshooting section
2. Review logs in `student_monitoring.log`
3. Check browser console (F12)
4. Ensure all dependencies are installed

---

**Made with ❤️ for better online education**

#### Teacher Dashboard
1. Navigate to `frontend-teacher` directory
2. Open `index.html` in a web browser
3. Or use a local server:
```bash
python -m http.server 8002
```
Access at `http://localhost:8002`

## Project Structure

```
project-root/
│
├── backend/
│   ├── main.py                    # FastAPI app with WebSocket endpoints
│   ├── vision/
│   │   ├── face_detection.py      # MediaPipe face detection
│   │   ├── gaze_tracking.py       # Eye direction tracking
│   │   └── confusion_logic.py     # Rule-based confusion detection
│   └── requirements.txt
│
├── frontend-student/
│   └── index.html                 # Student webcam interface
│
├── frontend-teacher/
│   └── index.html                 # Teacher monitoring dashboard
│
└── README.md
```

## How It Works

### 1. Student Side
- Opens webcam using browser MediaDevices API
- Captures frames every 400ms
- Converts frames to base64 JPEG
- Sends via WebSocket to backend
- Displays own status feedback

### 2. Backend Processing
- Receives frame via WebSocket
- Decodes and processes with OpenCV
- Runs MediaPipe Face Mesh detection
- Analyzes:
  - Number of faces (proctoring)
  - Gaze direction (proctoring)
  - Facial landmarks for confusion (engagement)
- Returns JSON result:
```json
{
  "timestamp": 1234567890,
  "emotion": "Confused",
  "proctor_status": "OK"
}
```

### 3. Teacher Dashboard
- Connects to backend via WebSocket
- Receives real-time updates
- Displays:
  - Current engagement state (Focused/Happy/Confused)
  - Proctoring status (OK/Alert)
  - Live activity timeline
  - Statistics counter

## Demo Checklist

When demonstrating:
1. Show student webcam capture starting
2. Show teacher dashboard updating live
3. Demonstrate confusion detection by:
   - Furrowing eyebrows
   - Making confused expression
   - Slight head tilt
4. Show proctoring alerts:
   - Cover face (no face detected)
   - Look away for 5+ seconds
5. Explain confusion logic in code:
   - Open `backend/vision/confusion_logic.py`
   - Point to thresholds and explain each condition

## API Endpoints

- `GET /` - Health check
- `WebSocket /ws/student` - Student video stream connection
- `WebSocket /ws/teacher` - Teacher dashboard connection

## Performance

- Frame processing: ~50-100ms per frame
- Update frequency: ~2-3 times per second
- Latency: <500ms end-to-end

## Troubleshooting

**Camera not working**: Check browser permissions for webcam access

**WebSocket connection failed**: Ensure backend is running on port 8000

**Slow processing**: Reduce frame send rate in student interface (increase timeout value)

**False confusion detections**: Adjust thresholds in `confusion_logic.py`

## Future Enhancements

- Multiple student monitoring
- Session recording and playback
- Advanced analytics and reports
- Attention heatmaps
- Audio engagement analysis

## License

MIT License
