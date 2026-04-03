import sqlite3
import json
import os

class SelfLearningKnowledgeBase:
    """
    Component 5: Self-Learning Engine
    
    Logs all decisions and interactions into a persistent SQLite database.
    Can be periodically analyzed by an LLM to automatically discover patterns
    and alter scoring weights.
    """
    def __init__(self, db_path="data/knowledge_base.db"):
        os.makedirs("data", exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self._init_db()

    def _init_db(self):
        # Create interactions log
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_name TEXT,
                original_answer TEXT,
                ai_strikes INTEGER,
                tier TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Create learned patterns
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT,
                observation TEXT,
                weight_modifier REAL
            )
        ''')
        self.conn.commit()

    def log_interaction(self, name, answer, stripes, tier):
        """Stores every evaluation for future reinforcement learning loops."""
        self.cursor.execute('''
            INSERT INTO interactions (candidate_name, original_answer, ai_strikes, tier)
            VALUES (?, ?, ?, ?)
        ''', (str(name), str(answer), int(stripes), str(tier)))
        self.conn.commit()

    def analyze_patterns(self):
        """
        Simulates the analytic cron job. After N candidates, the system reviews
        the DB to find insights (e.g. "Which AI fingerprints are most common?").
        """
        self.cursor.execute("SELECT ai_strikes FROM interactions WHERE tier='Reject - High AI Likelihood'")
        cheaters = self.cursor.fetchall()
        
        self.cursor.execute("SELECT COUNT(*) FROM interactions")
        total = self.cursor.fetchone()[0]
        
        if total == 0:
            return "No data to analyze."
            
        ai_ratio = len(cheaters) / total
        
        return {
            "total_processed_lifetime": total,
            "ai_rejection_rate": f"{ai_ratio * 100:.2f}%",
            "insight": "High volume of AI-generated responses detected. Suggest increasing penalty weight for 'delve'." if ai_ratio > 0.15 else "AI noise levels normal."
        }
