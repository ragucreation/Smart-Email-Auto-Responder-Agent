import sqlite3
import json
import os
from datetime import datetime

DB_PATH = "emails.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Emails table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS emails (
            id TEXT PRIMARY KEY,
            thread_id TEXT,
            sender TEXT,
            subject TEXT,
            body TEXT,
            received_at DATETIME,
            status TEXT DEFAULT 'unread' -- unread, read, archived
        )
    ''')
    
    # AI Analysis table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analysis (
            email_id TEXT PRIMARY KEY,
            intent TEXT,
            urgency TEXT,
            sentiment TEXT,
            category TEXT,
            lead_data TEXT, -- JSON string
            suggested_reply TEXT,
            reply_status TEXT DEFAULT 'pending', -- pending, approved, sent
            priority_score INTEGER DEFAULT 0,
            FOREIGN KEY (email_id) REFERENCES emails (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def save_email(email_data):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR IGNORE INTO emails (id, thread_id, sender, subject, body, received_at, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        email_data['id'],
        email_data['thread_id'],
        email_data['sender'],
        email_data['subject'],
        email_data['body'],
        email_data['received_at'],
        email_data.get('status', 'unread')
    ))
    conn.commit()
    conn.close()

def save_analysis(email_id, analysis_data):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO analysis (
            email_id, intent, urgency, sentiment, category, lead_data, suggested_reply, reply_status, priority_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        email_id,
        analysis_data.get('intent'),
        analysis_data.get('urgency'),
        analysis_data.get('sentiment'),
        analysis_data.get('category'),
        json.dumps(analysis_data.get('lead_data', {})),
        analysis_data.get('suggested_reply'),
        analysis_data.get('reply_status', 'pending'),
        analysis_data.get('priority_score', 0)
    ))
    conn.commit()
    conn.close()

def get_emails_with_analysis():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT e.*, a.intent, a.urgency, a.sentiment, a.category, a.lead_data, a.suggested_reply, a.reply_status, a.priority_score
        FROM emails e
        LEFT JOIN analysis a ON e.id = a.email_id
        ORDER BY e.received_at DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def update_reply_status(email_id, status):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE analysis SET reply_status = ? WHERE email_id = ?', (status, email_id))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
