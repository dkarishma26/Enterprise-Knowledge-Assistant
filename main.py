from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
from chatbot_rag import add_file,ask_question,ask_existing_document,ask_existing_with_uploaded_document,delete_file,load_existing_files,get_documents
from database import create_tables,add_document,get_database_documents,delete_document,save_chat,get_chat_history,delete_selected_chats

app = FastAPI()

class Question(BaseModel):
    question: str
    history: str = ""


@app.on_event("startup")
def startup():
    create_tables()
    load_existing_files()


@app.get("/")
def home():
    return {"message": "Enterprise Knowledge Assistant API is running"}


@app.get("/get_documents")
def documents():
    result = get_database_documents()
    return {"documents": result}


@app.post("/upload_document")
def upload_document(file: UploadFile = File(...)):
    status = add_file(file.filename, file.file)
    add_document(file.filename)
    return {"message": status}


@app.post("/ask_question")
def chat(
    question: str = Form(...),
    history: str = Form("")):
    result = ask_question(question, history=history)
    save_chat(question, result["answer"])
    return result


@app.get("/get_chat_history")
def chat_history():
    history = get_chat_history()
    return {"history": history}


@app.post("/ask_existing_documents")
def existing_documents(obj:Question):
    result = ask_existing_document(obj.question,obj.history)
    return result


@app.post("/ask_existing_with_uploaded_document")
def upload_document(
    file: UploadFile = File(...),
    question: str = Form(...),
    history: str = Form("")):
    result = ask_existing_with_uploaded_document(file.filename,file.file,question,history)
    return result


@app.delete("/delete/{filename}")
def remove_document(filename:str):
    result = delete_file(filename)
    delete_document(filename)
    return {"message": result}


@app.delete("/delete_selected_chats")
def remove_selected_chats(chat_ids: list[int]):
    result = delete_selected_chats(chat_ids)
    return {"message": result}