"""
Documents router - handles collaborative document editing
PROBLEM 1: Implements optimistic locking to prevent lost updates
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Document, User
from ..schemas import DocumentCreate, DocumentUpdate, DocumentResponse
from datetime import datetime

router = APIRouter()


@router.post("/", response_model=DocumentResponse)
async def create_document(doc: DocumentCreate, owner_id: int, db: Session = Depends(get_db)):
    """Create a new document"""
    # Verify user exists
    user = db.query(User).filter(User.id == owner_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_doc = Document(
        owner_id=owner_id,
        title=doc.title,
        content=doc.content,
        version=1
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    return db_doc


@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(doc_id: int, db: Session = Depends(get_db)):
    """Get document by ID"""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.put("/{doc_id}", response_model=DocumentResponse)
async def update_document(doc_id: int, update: DocumentUpdate, db: Session = Depends(get_db)):
    """
    Update document with OPTIMISTIC LOCKING (Problem 1 Fix)
    
    This endpoint implements optimistic locking:
    - Client sends the version number they have
    - Server checks if the version matches
    - If versions don't match, someone else updated it (conflict)
    - Return 409 Conflict so client can retry with latest version
    
    This prevents the Lost Update anomaly where concurrent edits overwrite each other
    """
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # OPTIMISTIC LOCKING CHECK
    if doc.version != update.version:
        # Version mismatch - someone else updated the document
        raise HTTPException(
            status_code=409,
            detail=f"Conflict: Document was modified. Current version: {doc.version}, your version: {update.version}. Please refresh and retry."
        )
    
    # Update the document and increment version
    doc.content = update.content
    doc.version += 1  # Increment version for next update
    doc.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(doc)
    
    return doc


@router.get("/user/{user_id}")
async def list_user_documents(user_id: int, db: Session = Depends(get_db)):
    """List all documents for a user"""
    documents = db.query(Document).filter(Document.owner_id == user_id).all()
    return documents
