from fastapi import APIRouter, HTTPException
from typing import List
from app.db.models import NoteResponse
from app.db.notes_db import get_all_notes, get_note

router = APIRouter()

@router.get("/notes", response_model=List[NoteResponse])
async def get_notes():
    """
    Get all notes from the database
    """
    try:
        notes = get_all_notes()
        return notes
    except Exception as e:
        print(f"Error retrieving notes: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not retrieve notes")

@router.get("/notes/{note_id}", response_model=NoteResponse)
async def get_note_by_id(note_id: str):
    """
    Get a specific note by ID
    """
    try:
        note = get_note(note_id)
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        return note
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error retrieving note {note_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not retrieve note") 