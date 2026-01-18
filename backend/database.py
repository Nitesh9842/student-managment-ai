"""
Database module for storing student monitoring data
"""
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import json


class Database:
    def __init__(self, db_path: str = "monitoring_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get a database connection"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT,
                status TEXT DEFAULT 'active'
            )
        """)
        
        # Monitoring events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS monitoring_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                student_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                emotion TEXT NOT NULL,
                proctor_status TEXT NOT NULL,
                gaze_direction TEXT,
                is_alert INTEGER DEFAULT 0,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        """)
        
        # Analytics summary table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS session_analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                student_id TEXT NOT NULL,
                total_duration INTEGER,
                focused_count INTEGER DEFAULT 0,
                happy_count INTEGER DEFAULT 0,
                confused_count INTEGER DEFAULT 0,
                alert_count INTEGER DEFAULT 0,
                engagement_score REAL,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_session(self, student_id: str) -> int:
        """Create a new monitoring session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO sessions (student_id, start_time, status)
            VALUES (?, ?, 'active')
        """, (student_id, datetime.now().isoformat()))
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        if session_id is None:
            raise RuntimeError("Failed to create session: no lastrowid returned")
        
        return session_id
    
    def end_session(self, session_id: int):
        """End a monitoring session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE sessions
            SET end_time = ?, status = 'completed'
            WHERE id = ?
        """, (datetime.now().isoformat(), session_id))
        
        conn.commit()
        conn.close()
        
        # Generate analytics
        self.generate_session_analytics(session_id)
    
    def log_event(self, session_id: int, student_id: str, event_data: Dict):
        """Log a monitoring event"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        is_alert = 0 if event_data.get('proctor_status') == 'OK' else 1
        
        cursor.execute("""
            INSERT INTO monitoring_events 
            (session_id, student_id, timestamp, emotion, proctor_status, gaze_direction, is_alert)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            session_id,
            student_id,
            datetime.now().isoformat(),
            event_data.get('emotion', 'Unknown'),
            event_data.get('proctor_status', 'Unknown'),
            event_data.get('gaze_direction', 'Unknown'),
            is_alert
        ))
        
        conn.commit()
        conn.close()
    
    def generate_session_analytics(self, session_id: int):
        """Generate analytics summary for a session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get session data
        cursor.execute("""
            SELECT student_id, start_time, end_time
            FROM sessions
            WHERE id = ?
        """, (session_id,))
        
        session = cursor.fetchone()
        if not session:
            conn.close()
            return
        
        student_id, start_time, end_time = session
        
        # Calculate statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_events,
                SUM(CASE WHEN emotion = 'Focused' THEN 1 ELSE 0 END) as focused,
                SUM(CASE WHEN emotion = 'Happy' THEN 1 ELSE 0 END) as happy,
                SUM(CASE WHEN emotion = 'Confused' THEN 1 ELSE 0 END) as confused,
                SUM(is_alert) as alerts
            FROM monitoring_events
            WHERE session_id = ?
        """, (session_id,))
        
        stats = cursor.fetchone()
        total, focused, happy, confused, alerts = stats
        
        # Calculate engagement score (0-100)
        if total > 0:
            engagement_score = ((focused * 1.0 + happy * 0.8 - confused * 0.5) / total) * 100
            engagement_score = max(0, min(100, engagement_score))
        else:
            engagement_score = 0
        
        # Calculate duration
        if start_time and end_time:
            start_dt = datetime.fromisoformat(start_time)
            end_dt = datetime.fromisoformat(end_time)
            duration = int((end_dt - start_dt).total_seconds())
        else:
            duration = 0
        
        # Insert analytics
        cursor.execute("""
            INSERT INTO session_analytics 
            (session_id, student_id, total_duration, focused_count, happy_count, 
             confused_count, alert_count, engagement_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (session_id, student_id, duration, focused, happy, confused, alerts, engagement_score))
        
        conn.commit()
        conn.close()
    
    def get_session_analytics(self, session_id: int) -> Optional[Dict]:
        """Get analytics for a session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM session_analytics
            WHERE session_id = ?
        """, (session_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'session_id': row[1],
                'student_id': row[2],
                'total_duration': row[3],
                'focused_count': row[4],
                'happy_count': row[5],
                'confused_count': row[6],
                'alert_count': row[7],
                'engagement_score': row[8]
            }
        return None
    
    def get_recent_sessions(self, student_id: Optional[str] = None, limit: int = 10) -> List[Dict]:
        """Get recent sessions"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if student_id:
            cursor.execute("""
                SELECT s.*, sa.engagement_score
                FROM sessions s
                LEFT JOIN session_analytics sa ON s.id = sa.session_id
                WHERE s.student_id = ?
                ORDER BY s.start_time DESC
                LIMIT ?
            """, (student_id, limit))
        else:
            cursor.execute("""
                SELECT s.*, sa.engagement_score
                FROM sessions s
                LEFT JOIN session_analytics sa ON s.id = sa.session_id
                ORDER BY s.start_time DESC
                LIMIT ?
            """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': row[0],
                'student_id': row[1],
                'start_time': row[2],
                'end_time': row[3],
                'status': row[4],
                'engagement_score': row[5] if len(row) > 5 else None
            }
            for row in rows
        ]
