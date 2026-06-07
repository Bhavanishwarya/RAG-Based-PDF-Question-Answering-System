from fastapi import FastAPI
from fastapi import UploadFile
from fastapi import File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rag import load_pdf
from rag import ask_question

import os

app = FastAPI()

# CORS

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads folder if not exists

os.makedirs("uploads", exist_ok=True)


class QuestionRequest(BaseModel):
    question: str


@app.get("/")
def root():

    return {
        "message": "RAG API Running"
    }


@app.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...)
):

    file_path = os.path.join(
        "uploads",
        file.filename
    )

    with open(file_path, "wb") as buffer:

        buffer.write(
            await file.read()
        )

    load_pdf(file_path)

    return {
        "message": f"{file.filename} uploaded successfully"
    }


@app.post("/ask")
def ask(
    req: QuestionRequest
):

    answer = ask_question(
        req.question
    )

    return {
        "answer": answer
    }