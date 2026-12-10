from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
from chatbot_rag import add_file,ask_question,ask_existing_document,ask_existing_with_uploaded_document,delete_file,load_existing_files,get_documents

app = FastAPI()

class Question(BaseModel):
    question: str
    history: str = ""


@app.on_event("startup")
def startup():
    load_existing_files()


@app.get("/")
def home():
    return {"message": "Enterprise Knowledge Assistant API is running"}

@app.get("/get_documents")
def documents():
    return {"documents": get_documents()}


@app.post("/upload_document")
def upload_document(file: UploadFile = File(...)):
    status = add_file(file.filename, file.file)
    return {"message": status}


@app.post("/ask_question")
def chat(
    question: str = Form(...),
    history: str = Form("")
):
    result = ask_question(question, history=history)
    return result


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
    return {"message": result}
