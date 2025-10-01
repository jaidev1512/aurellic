import sqlite3
import json
import uuid
from datetime import datetime
from typing import List, Optional
from app.db.models import Note, NoteResponse

DATABASE_PATH = "notes.db"

def init_db():
    """Initialize the SQLite database with notes table"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            summary TEXT NOT NULL,
            tags TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            embedding TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def save_note(note: Note) -> str:
    """Save a note to the database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    note_id = str(uuid.uuid4())
    tags_json = json.dumps(note.tags)
    embedding_json = json.dumps(note.embedding) if note.embedding else None
    
    cursor.execute('''
        INSERT INTO notes (id, title, url, summary, tags, embedding)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (note_id, note.title, note.url, note.summary, tags_json, embedding_json))
    
    conn.commit()
    conn.close()
    
    return note_id

def get_note(note_id: str) -> Optional[NoteResponse]:
    """Get a note by ID"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, title, url, summary, tags, created_at
        FROM notes WHERE id = ?
    ''', (note_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return NoteResponse(
            id=row[0],
            title=row[1],
            url=row[2],
            summary=row[3],
            tags=json.loads(row[4]),
            created_at=datetime.fromisoformat(row[5])
        )
    return None

def get_all_notes() -> List[NoteResponse]:
    """Get all notes from database"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, title, url, summary, tags, created_at
        FROM notes ORDER BY created_at DESC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    notes = []
    for row in rows:
        notes.append(NoteResponse(
            id=row[0],
            title=row[1],
            url=row[2],
            summary=row[3],
            tags=json.loads(row[4]),
            created_at=datetime.fromisoformat(row[5])
        ))
    
    return notes

def get_note_with_embedding(note_id: str) -> Optional[Note]:
    """Get a note with embedding data"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, title, url, summary, tags, created_at, embedding
        FROM notes WHERE id = ?
    ''', (note_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        embedding = json.loads(row[6]) if row[6] else None
        return Note(
            id=row[0],
            title=row[1],
            url=row[2],
            summary=row[3],
            tags=json.loads(row[4]),
            created_at=datetime.fromisoformat(row[5]),
            embedding=embedding
        )
    return None

def check_url_exists(url: str) -> Optional[str]:
    """Check if URL already exists, return note_id if found"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT id FROM notes WHERE url = ?', (url,))
    row = cursor.fetchone()
    conn.close()
    
    return row[0] if row else None 