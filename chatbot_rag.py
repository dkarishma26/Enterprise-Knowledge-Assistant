from PyPDF2 import PdfReader
from docx import Document
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()


llm = ChatGroq(model="openai/gpt-oss-120b")
db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection("company_knowledge")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1500,
    chunk_overlap=250
)

NOT_FOUND_MESSAGE = "I couldn't find sufficient information in company documents."

EXISTING_FILES = [
    "01_HR_Leave_and_Attendance_Policy.pdf",
    "02_Remote_Work_and_Benefits_Standard.docx",
    "03_Employee_Onboarding_Guide.pdf",
    "04_IT_Security_Guidelines.txt",
    "05_Company_and_Product_FAQ.docx",
    "06_People_Operations_Meeting_Notes_18_Sep_2026.pdf",
    "07_Probation_Performance_and_HR_Responsibilities.docx",
    "08_Data_Handling_and_Incident_Response.txt"
]


def read_file(filename, file):
    if filename.endswith(".pdf"):
        reader = PdfReader(file)
        pages = []
        page_number = 1
        for page in reader.pages:
            text = page.extract_text()
            pages.append((page_number, text))
            page_number += 1
        return pages
    
    elif filename.endswith(".docx"):
        doc = Document(file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return [(0, text)]

    elif filename.endswith(".txt"):
        text = file.read().decode("utf-8")
        return [(0, text)]

    else:
        raise ValueError("Unsupported file format")


def add_file(filename, file, origin="upload"):
    existing = collection.get(where={"doc_id": filename})
    if existing["ids"]:
        return "Document already exists"

    pages = read_file(filename, file)

    ids = []
    chunks = []
    metadata = []
    for page_number, text in pages:
        text_chunks = splitter.split_text(text)
        chunk_number = 0
        for chunk in text_chunks:
            ids.append(filename + "_" + str(page_number) + "_" + str(chunk_number))
            chunks.append(chunk)
            metadata.append({
                "doc_id": filename,
                "source": filename,
                "page": page_number,
                "origin": origin
            })
            chunk_number += 1

    if len(chunks) == 0:
        return "No text found in document"

    collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadata
    )
    return "Document added successfully"


def delete_file(filename):
    collection.delete(where={"doc_id": filename})
    return "Document deleted successfully"


def ask_question(question, existing_only=False, history=""):
    if existing_only:
        results = collection.query(
            query_texts=[question],
            n_results=5,
            where={"origin": "seed"}
        )
    else:
        results = collection.query(
            query_texts=[question],
            n_results=5
        )

    documents = results["documents"][0]
    metadata = results["metadatas"][0]

    if len(documents) == 0:
        return {
            "answer": NOT_FOUND_MESSAGE,
            "sources": []
        }

    context = ""
    for i in range(len(documents)):
        context += "Source: " + metadata[i]["source"] + "\n"
        context += documents[i] + "\n\n"

    prompt = f"""
    You are an Enterprise Knowledge Assistant. Answer the user's question clearly, concisely, and naturally using ONLY the provided context.
    
    Rules:
    - Summarize the information in plain, readable sentences (do not copy raw PDF formatting, arrows, or extra line breaks).
    - Keep the answer brief (2 to 4 sentences or short bullet points).
    - If the answer is not in the context, reply exactly with: {NOT_FOUND_MESSAGE}

    Previous conversation:
    {history}

    Context:
    {context}

    Question:
    {question}
    """

    answer = llm.invoke(prompt).content

    sources = []

    for info in metadata:
        source = (info["source"], info["page"])
        if source not in sources:
            sources.append(source)
    return {
        "answer": answer,
        "sources": sources
    }


def ask_existing_document(question, history=""):
    return ask_question(question, True, history)


def ask_existing_with_uploaded_document(filename, file, question, history=""):
    status = add_file(filename, file)
    result = ask_question(question, history=history)
    result["ingest_status"] = status
    return result


def load_existing_files():
    for filename in EXISTING_FILES:
        file = open("data/" + filename, "rb")
        status = add_file(filename, file, "seed")
        print(filename, status)
        file.close()

def get_documents():
    result = collection.get(include=["metadatas"])
    documents = []
    for metadata in result["metadatas"]:
        filename = metadata["doc_id"]
        if filename not in documents:
            documents.append(filename)
    return documents


if __name__ == "__main__":
    load_existing_files()
    result = ask_existing_document("What is the company's paternity leave policy?")
    print(result)