import os
import django
import uuid

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm

from django.contrib.auth.models import User
from todos.models import Todo, Document, ChatMessage
from auth import hash_password, verify_password, create_token, get_current_user
from rag import extract_text, store_document, search_document, delete_document
from ai import get_answer

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Auth ─────────────────────────────────────────────
@app.post("/signup")
def signup(data: dict):
    if User.objects.filter(username=data["username"]).exists():
        raise HTTPException(status_code=400, detail="Username already taken")
    user = User.objects.create(
        username=data["username"],
        password=hash_password(data["password"])
    )
    token = create_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    try:
        user = User.objects.get(username=form_data.username)
    except User.DoesNotExist:
        raise HTTPException(status_code=401, detail="Wrong username or password")
    if not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail="Wrong username or password")
    token = create_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}


# ── Todos ─────────────────────────────────────────────
@app.get("/todos")
def get_todos(current_user=Depends(get_current_user)):
    return list(Todo.objects.filter(user=current_user).values("id", "title", "done"))

@app.post("/todos")
def create_todo(data: dict, current_user=Depends(get_current_user)):
    todo = Todo.objects.create(title=data["title"], user=current_user)
    return {"id": todo.id, "title": todo.title, "done": todo.done}

@app.patch("/todos/{id}")
def toggle_todo(id: int, current_user=Depends(get_current_user)):
    try:
        todo = Todo.objects.get(id=id, user=current_user)
    except Todo.DoesNotExist:
        raise HTTPException(status_code=404, detail="Not found")
    todo.done = not todo.done
    todo.save()
    return {"id": todo.id, "done": todo.done}

@app.delete("/todos/{id}")
def delete_todo(id: int, current_user=Depends(get_current_user)):
    deleted = Todo.objects.filter(id=id, user=current_user).delete()
    if deleted[0] == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"message": "deleted"}


# ── Documents ─────────────────────────────────────────
@app.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)
):
    # Validate file type
    ext = file.filename.split(".")[-1].lower()
    if ext not in ["pdf", "txt", "docx"]:
        raise HTTPException(status_code=400, detail="Only PDF, TXT, DOCX allowed")

    # Read file bytes
    file_bytes = await file.read()

    # Extract text
    text = extract_text(file_bytes, ext)
    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from file")

    # Unique collection per user+document
    collection_name = f"user{current_user.id}_{uuid.uuid4().hex[:8]}"

    # Store in ChromaDB
    chunk_count = store_document(text, collection_name)

    # Save metadata in PostgreSQL
    doc = Document.objects.create(
        user=current_user,
        filename=file.filename,
        file_type=ext,
        chroma_collection=collection_name
    )

    return {
        "id": doc.id,
        "filename": doc.filename,
        "file_type": doc.file_type,
        "chunks": chunk_count,
        "uploaded_at": str(doc.uploaded_at)
    }


@app.get("/documents")
def get_documents(current_user=Depends(get_current_user)):
    docs = Document.objects.filter(user=current_user).values(
        "id", "filename", "file_type", "uploaded_at"
    )
    return list(docs)


@app.delete("/documents/{id}")
def delete_document_route(id: int, current_user=Depends(get_current_user)):
    try:
        doc = Document.objects.get(id=id, user=current_user)
    except Document.DoesNotExist:
        raise HTTPException(status_code=404, detail="Not found")
    delete_document(doc.chroma_collection)
    doc.delete()
    return {"message": "deleted"}


# ── RAG Chat ──────────────────────────────────────────
@app.post("/documents/{id}/ask")
def ask_question(
    id: int,
    data: dict,
    current_user=Depends(get_current_user)
):
    # Verify document belongs to user
    try:
        doc = Document.objects.get(id=id, user=current_user)
    except Document.DoesNotExist:
        raise HTTPException(status_code=404, detail="Document not found")

    question = data.get("question", "").strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is required")

    # Search ChromaDB for relevant chunks
    chunks = search_document(question, doc.chroma_collection)

    # Get AI answer
    answer = get_answer(question, chunks)

    # Save to PostgreSQL
    msg = ChatMessage.objects.create(
        user=current_user,
        document=doc,
        question=question,
        answer=answer
    )

    return {
        "question": question,
        "answer": answer,
        "created_at": str(msg.created_at)
    }


@app.get("/documents/{id}/history")
def get_chat_history(id: int, current_user=Depends(get_current_user)):
    try:
        doc = Document.objects.get(id=id, user=current_user)
    except Document.DoesNotExist:
        raise HTTPException(status_code=404, detail="Not found")
    messages = ChatMessage.objects.filter(
        user=current_user, document=doc
    ).values("question", "answer", "created_at").order_by("created_at")
    return list(messages)