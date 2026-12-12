import time
import requests
import streamlit as st


# PAGE CONFIGURATION 

st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="centered"
)


# PAGE DESIGN 

st.markdown("""
    <style>
        .block-container {
            padding-top: 2.5rem;
            padding-bottom: 1rem;
        }
    </style>
""", unsafe_allow_html=True)


# INITIALIZE CHAT

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I'm your company knowledge assistant. Ask me anything about your uploaded documents!"
        }
    ]


# HEADER 

col1, col2 = st.columns([5, 1], vertical_alignment="center")

with col1:

    st.markdown(
        """
        <div style="text-align:center;">
            <h1 style="margin:0; font-size:42px; line-height:1;">
                🤖 AI Chat Assistant
            </h1>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:

    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hello! I'm your company knowledge assistant. Ask me anything about your uploaded documents!"
            }
        ]

        st.rerun()

st.divider()


# TYPING EFFECT 

def stream_text(text):

    for word in text.split(" "):
        yield word + " "
        time.sleep(0.03)


# DISPLAY CHAT HISTORY 

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander("📚 View Referenced Sources"):

                for source in message["sources"]:
                    st.write(f"• {source}")


# USER INPUT 

question = st.chat_input("Ask something about company documents...")

if question:

    with st.chat_message("user"):
        st.markdown(question)

    history = ""

    for message in st.session_state.messages[1:]:

        history += (
            message["role"] + ": "
            + message["content"] + "\n"
        )

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("assistant"):

        with st.spinner("Searching documents and thinking..."):

            try:

                response = requests.post(
                    "http://127.0.0.1:8000/ask_question",
                    data={
                        "question": question,
                        "history": history
                    },
                    timeout=120
                )

                if response.status_code == 200:

                    result = response.json()

                    if "answer" in result:

                        answer = result["answer"]
                        sources = result.get("sources", [])

                        st.write_stream(stream_text(answer))

                        if sources:

                            with st.expander("📚 View Referenced Sources"):

                                for source in sources:
                                    st.write(f"• {source}")

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })

                    else:

                        st.error("Backend response does not contain an answer.")
                        st.write(result)

                else:

                    st.error(
                        f"Backend Error: Status Code {response.status_code}"
                    )

                    st.write("Error Details:")

                    try:
                        st.write(response.json())
                    except ValueError:
                        st.write(response.text)

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to FastAPI. "
                    "Make sure the backend is running on port 8000."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The backend took too long to respond. "
                    "Check your backend and LLM."
                )

            except requests.exceptions.RequestException as error:

                st.error(f"Request failed: {error}")

            except ValueError:

                st.error("Backend returned an invalid JSON response.")
