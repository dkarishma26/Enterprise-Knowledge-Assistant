# Enterprise Knowledge Assistant

An AI-powered Enterprise Knowledge Assistant that allows employees to upload, manage, and interact with company documents through an intelligent conversational interface.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-aware answers.

## Features

### 1. Document Management
- Upload PDF, DOCX, and TXT documents.
- View all uploaded documents.
- Delete individual or multiple documents.
- Store document information in a MySQL database.

### 2. AI Chat Assistant
- Ask questions based on uploaded company documents.
- Retrieve relevant information using semantic search.
- Generate context-aware answers using an LLM.
- Maintain conversation history during the session.
- Display relevant document sources.

### 3. RAG Pipeline
- Extract text from uploaded documents.
- Split documents into smaller chunks.
- Generate embeddings for document chunks.
- Store and retrieve embeddings using ChromaDB.
- Retrieve relevant chunks based on user queries.
- Generate answers using the retrieved context.

## Technologies Used

| Category | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MySQL |
| Vector Database | ChromaDB |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| API Communication | REST API |
| Version Control | Git & GitHub |


# Project Structure

```text
Enterprise-Knowledge-Assistant/
│
├── frontend/
│   ├── Home.py
│   │
│   └── pages/
│       ├── Document_Management.py
│       └── AI_Chat_Assistant.py
│
├── data/
├── chroma_db/
│
├── main.py
├── chatbot_rag.py
├── database.py
├── requirements.txt
├── .gitignore
└── README.md
```

### Database Initialization

Run the following command to initialize the database:

```bash
python database.py
```

This creates the `enterprise_assistant.db` SQLite database file, which is used to store application data such as chat history.

The database file is generated automatically when `database.py` is executed. There is no need to create it manually.


## Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

### 2. Navigate to the Project Directory

```bash
cd Enterprise-Knowledge-Assistant
```

### 3. Configure Environment Variables

Create a `.env` file in the project's root directory.

Add your Groq API key:

```env
GROQ_API_KEY = 'your_groq_api_key'
```

Replace `your_groq_api_key` with your actual Groq API key.

Load the API key in your RAG pipeline using `python-dotenv`:

```python
from dotenv import load_dotenv
load_dotenv()
```
The API key is used to authenticate with the Groq API for LLM-based response generation.

### 4. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure MySQL

- Make sure MySQL Server is running.
- Create the required database.
- Configure your database connection details in the project.

### 7. Start the FastAPI Backend

```bash
uvicorn main:app --reload
```

The backend will run at:

http://127.0.0.1:8000

FastAPI documentation:

http://127.0.0.1:8000/docs

### 8. Start the Streamlit Frontend

Open another terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/home.py
```

The application will open in your browser.

## Application Workflow

1. Upload company documents through the Document Management page.
2. Extract and process document content.
3. Divide the extracted text into chunks.
4. Generate embeddings and store them in ChromaDB.
5. Ask questions through the AI Chat Assistant.
6. Retrieve relevant document chunks using semantic search.
7. Generate answers based on the retrieved context.

## Future Enhancements

- User authentication and role-based access.
- Support for additional document formats.
- Improved conversation management.
- Document-level access permissions.
- Deployment on a cloud platform.

## Author

**Karishma Deshmukh**


