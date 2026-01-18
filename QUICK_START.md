# 🚀 Quick Start Guide

## Getting Started in 3 Steps

### Step 1: Install Dependencies

Open a terminal in the project folder and run:

```bash
# Create virtual environment
python -m venv .venv

# Activate it (Windows)
.venv\Scripts\activate

# Activate it (Linux/Mac)
source .venv/bin/activate

# Install packages
cd backend
pip install -r requirements.txt
```

### Step 2: Start the Backend Server

**Windows:**
```bash
start_backend.bat
```

**Linux/Mac:**
```bash
chmod +x start_backend.sh
./start_backend.sh
```

**Or manually:**
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

✅ You should see: "Application startup complete"

### Step 3: Open the Interfaces

**For Students:**
- Double-click `start_student.bat` (Windows)
- Or open `frontend-student/index.html` in your browser
- Enter your Student ID and click "Start Session"

**For Teachers:**
- Double-click `start_teacher.bat` (Windows)
- Or open `frontend-teacher/index.html` in your browser
- Monitor all active students in real-time

## 📋 System Requirements

- Python 3.8 or higher
- Webcam
- Modern browser (Chrome, Firefox, Edge)
- Windows, Linux, or macOS

## ✅ Test Your Setup

1. **Check Python version:**
   ```bash
   python --version
   ```
   Should be 3.8 or higher

2. **Test backend:**
   ```bash
   # Start backend, then visit:
   http://localhost:8000
   ```
   Should see: `{"status": "Student Monitoring System Running"}`

3. **Test student interface:**
   - Open student interface
   - Enter ID: "TEST001"
   - Click "Start Session"
   - Allow webcam access
   - You should see your video and status updates

4. **Test teacher dashboard:**
   - Open teacher dashboard
   - Should show "Connected to Server"
   - Will display students as they connect

## 🐛 Common Issues

### "Python is not recognized"
- Install Python from python.org
- Make sure to check "Add Python to PATH" during installation

### "Module not found"
- Make sure virtual environment is activated
- Run: `pip install -r backend/requirements.txt`

### "Webcam not working"
- Allow browser to access camera
- Check if another app is using the camera
- Try a different browser

### "Cannot connect to server"
- Make sure backend is running (check terminal)
- Backend should be at http://localhost:8000
- Check firewall settings

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed information
- Check [config.py](backend/config.py) to customize settings
- View logs in `student_monitoring.log` for debugging

## 💡 Tips

- Keep the backend terminal open while using the system
- Multiple students can connect simultaneously
- Teacher dashboard auto-reconnects if connection drops
- Student IDs are saved in browser (localStorage)
- All session data is stored in `monitoring_data.db`

## 🎯 Demo Flow

1. **Start backend** → Wait for "Application startup complete"
2. **Open teacher dashboard** → Should show "Connected"
3. **Open student interface** → Enter ID "Student1"
4. **Start session** → Allow webcam
5. **Watch teacher dashboard** → See Student1 appear
6. **Open another browser tab** → New student "Student2"
7. **Monitor both students** → See real-time updates

---

**Need help?** Check the troubleshooting section in README.md
