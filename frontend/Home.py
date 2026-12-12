import requests
import streamlit as st


st.set_page_config(
    page_title="Enterprise Knowledge Assistant",
    page_icon="🤖"
)

# PAGE DESIGN 

st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
            padding-left: 2rem;
            padding-right: 2rem;
            max-width: 100%;
        }

        [data-testid="stSidebar"] {
            min-width: 220px;
            max-width: 220px;
        }
    </style>
""", unsafe_allow_html=True)


# HEADER 

st.title("🤖 Enterprise Knowledge Assistant")

st.write("Welcome to your company knowledge dashboard!")

st.subheader("Dashboard")


# GET DOCUMENTS FROM SQL 

try:
    response = requests.get(
        "http://127.0.0.1:8000/get_documents",
        timeout=10
    )

    response.raise_for_status()

    documents = response.json()["documents"]

    total_documents = len(documents)

except requests.exceptions.RequestException:
    documents = []
    total_documents = 0
    st.error("Unable to load documents. Check whether FastAPI is running.")

except (KeyError, TypeError):
    documents = []
    total_documents = 0
    st.error("Invalid document data received from the backend.")


# GET CHAT HISTORY FROM SQL 

try:
    response = requests.get(
        "http://127.0.0.1:8000/get_chat_history",
        timeout=10
    )

    response.raise_for_status()

    conversations = response.json()["history"]

    # Show newest conversations first
    conversations.reverse()

except requests.exceptions.RequestException:
    conversations = []
    st.error("Unable to load conversation history.")

except (KeyError, TypeError):
    conversations = []
    st.error("Invalid conversation data received from the backend.")


# DASHBOARD STATISTICS 

col1, col2 = st.columns(2, gap="small")

with col1:
    with st.container(border=True):
        st.metric(
            "📄 Total Files in Database",
            total_documents
        )

with col2:
    with st.container(border=True):
        st.metric(
            "💬 Total Conversations",
            len(conversations)
        )

st.divider()


# RECENT CONVERSATIONS 

st.subheader("💬 Recent Conversations")

if conversations:

    conversation_data = []

    for chat in conversations[:10]:

        conversation_data.append({
            "Select": False,
            "Chat ID": chat[0],
            "Question": chat[1],
            "Answer": chat[2],
            "Asked On": chat[3]
        })

    edited_data = st.data_editor(
        conversation_data,
        column_config={
            "Select": st.column_config.CheckboxColumn(
                "Select",
                default=False
            ),
            "Chat ID": None
        },
        disabled=["Question", "Answer", "Asked On"],
        hide_index=True,
        use_container_width=True
    )

    # Get selected conversation IDs
    selected_chat_ids = []

    for chat in edited_data:

        if chat["Select"]:
            selected_chat_ids.append(chat["Chat ID"])

    # Show delete button only when a conversation is selected
    if selected_chat_ids:

        col1, col2, col3 = st.columns([1, 1, 1])

        with col2:

            if st.button(
                "🗑️ Delete Selected Conversation",
                use_container_width=True
            ):

                try:

                    response = requests.delete(
                        "http://127.0.0.1:8000/delete_selected_chats",
                        json=selected_chat_ids,
                        timeout=10
                    )

                    response.raise_for_status()

                    st.success("Selected conversations deleted successfully!")

                    st.rerun()

                except requests.exceptions.RequestException:

                    st.error("Unable to delete conversations.")