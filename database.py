import sqlite3


def create_tables():

    conn = sqlite3.connect("enterprise_assistant.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history (
        chat_id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT,
        answer TEXT,
        chat_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
    print("Database and tables created successfully!")




def add_document(filename):

    conn = sqlite3.connect("enterprise_assistant.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO documents (filename)
        VALUES (?)
    """, (filename,))

    conn.commit()
    conn.close()
    print("Document added successfully!")




def get_database_documents():

    conn = sqlite3.connect("enterprise_assistant.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM documents")

    documents = cursor.fetchall()

    conn.close()

    return documents




def delete_document(filename):

    conn = sqlite3.connect("enterprise_assistant.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM documents
        WHERE filename = ?
    """, (filename,))

    conn.commit()
    conn.close()
    print("Document deleted successfully!")




def save_chat(question, answer):

    conn = sqlite3.connect("enterprise_assistant.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO chat_history (question, answer)
        VALUES (?, ?)
    """, (question, answer))

    conn.commit()
    conn.close()
    print("Chat saved successfully!")




def get_chat_history():

    conn = sqlite3.connect("enterprise_assistant.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM chat_history
        ORDER BY chat_id ASC
    """)

    history = cursor.fetchall()

    conn.close()

    return history




def delete_selected_chats(chat_ids):

    conn = sqlite3.connect("enterprise_assistant.db")
    cursor = conn.cursor()

    for chat_id in chat_ids:

        cursor.execute("""
            DELETE FROM chat_history
            WHERE chat_id = ?
        """, (chat_id,))

    conn.commit()
    conn.close()

    return "Selected conversations deleted successfully!"