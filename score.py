"""
score.py - Score Calculation & SQLite High Score Storage
"""

import os
import sqlite3
from datetime import datetime

# Path to the SQLite database
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scores.db")

def init_db():
    """Initializes the SQLite database and creates the highscores table if it doesn't exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS highscores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            player_name TEXT,
            difficulty TEXT,
            score INTEGER,
            total INTEGER,
            percentage REAL
        )
    ''')
    conn.commit()
    conn.close()

# Ensure the database is initialized automatically when this module is imported
init_db()

# --- SCORE CALCULATION ---
def calculate_percentage(correct, total):
    if total == 0:
        return 0.0
    return (correct / total) * 100

def get_grade(percentage):
    if percentage >= 90:
        return ("A+", "Outstanding! You're a Python pro! 🌟")
    elif percentage >= 80:
        return ("A", "Excellent work! Keep it up! 🎉")
    elif percentage >= 70:
        return ("B", "Great job! You're doing well! 👍")
    elif percentage >= 60:
        return ("C", "Good effort! A little more practice will help! 💪")
    elif percentage >= 50:
        return ("D", "You passed! But there's room for improvement. 📚")
    else:
        return ("F", "Don't give up! Keep practicing and try again! 🔄")

# --- HIGH SCORE STORAGE ---
def save_high_score(player_name, score, total, percentage, difficulty):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO highscores (timestamp, player_name, difficulty, score, total, percentage)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (timestamp, player_name, difficulty.upper(), score, total, percentage))
    conn.commit()
    conn.close()

def load_high_scores():
    """
    Reads and returns the top 10 high scores from the database, formatted as strings
    to match the original text file output format for the frontend.
    """
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Select top 10 scores, ordering by percentage descending
    cursor.execute('''
        SELECT timestamp, player_name, difficulty, score, total, percentage 
        FROM highscores 
        ORDER BY percentage DESC 
        LIMIT 10
    ''')
    rows = cursor.fetchall()
    conn.close()
    
    # Format the rows to match exactly what app.py expects
    formatted_scores = []
    for row in rows:
        timestamp, name, diff, score, total, percent = row
        formatted_entry = f"{timestamp} | {name} | {diff} | {score}/{total} | {percent:.1f}%\n"
        formatted_scores.append(formatted_entry)
        
    return formatted_scores