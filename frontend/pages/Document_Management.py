import requests
import streamlit as st


st.set_page_config(
    page_title="Document Management",
    page_icon="📁",
    layout="wide"
)

st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem;
            padding-bottom: 1rem;
        }
    </style>
""", unsafe_allow_html=True)


st.title("📁 Document Management")


# UPLOAD DOCUMENT 

st.subheader("Upload a Document")

with st.container(border=True):

    uploaded_file = st.file_uploader("Choose a document",type=["pdf", "docx", "txt"])

    with st.container(horizontal_alignment="center"):
        if st.button("Upload Document"):

            if uploaded_file is not None:

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue()
                    )
                }

                try:

                    response = requests.post(
                        "http://127.0.0.1:8000/upload_document",
                        files=files
                    )

                    if response.status_code == 200:

                        result = response.json()

                        st.success(result["message"])

                        st.session_state["recent_uploads"] = (
                            st.session_state.get("recent_uploads", 0) + 1
                        )

                        st.rerun()

                    else:

                        st.error("Unable to upload document.")

                except requests.exceptions.ConnectionError:

                    st.error("Cannot connect to FastAPI.")

            else:

                st.warning("Please select a document first.")

st.divider()


# VIEW DOCUMENTS 

st.subheader("Existing Documents")

try:

    response = requests.get(
        "http://127.0.0.1:8000/get_documents",
        timeout=10
    )

    if response.status_code == 200:

        documents = response.json()["documents"]

        st.caption(f"Total documents: {len(documents)}")

        if len(documents) == 0:

            st.info("No documents available.")

        else:

            # Extract filenames from SQLite records
            filenames = []

            for document in documents:

                filename = document[1]

                filenames.append(filename)


            # Create document table
            document_data = []

            for filename in filenames:

                document_data.append({
                    "Select": False,
                    "Document": "📄 " + filename
                })


            edited_data = st.data_editor(
                document_data,
                hide_index=True,
                use_container_width=True,
                disabled=["Document"],
                column_order=["Document", "Select"],
                column_config={

                    "Document": st.column_config.TextColumn(
                        "File Name",
                        width="large"
                    ),

                    "Select": st.column_config.CheckboxColumn(
                        "Select files to delete",
                        default=False
                    )
                }
            )


            # Find selected documents
            selected_files = []

            for i in range(len(edited_data)):

                if edited_data[i]["Select"]:

                    selected_files.append(filenames[i])


            # Show delete button only when files are selected
            if len(selected_files) > 0:

                st.write("")

                col1, col2, col3 = st.columns([1, 1, 1])

                with col2:

                    if st.button(
                        f"🗑️ Delete Selected Files ({len(selected_files)})",
                        type="primary",
                        use_container_width=True
                    ):

                        errors = []

                        for filename in selected_files:

                            delete_response = requests.delete(
                                "http://127.0.0.1:8000/delete/{filename}",
                                timeout=10
                            )

                            if delete_response.status_code != 200:

                                errors.append(filename)


                        if len(errors) == 0:

                            st.success(
                                "Selected documents deleted successfully!"
                            )

                            st.rerun()

                        else:

                            st.error(
                                f"Unable to delete: {', '.join(errors)}"
                            )

    else:

        st.error("Unable to load documents.")


except requests.exceptions.ConnectionError:

    st.error("Backend server is offline. Start FastAPI first.")

except requests.exceptions.RequestException as error:

    st.error(f"Request failed: {error}")
