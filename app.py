import streamlit as st
import os
from google import genai
import pdfplumber

# Local client setup - make sure your active key is here!
# Streamlit reads this securely from its hidden settings dashboard!
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

st.set_page_config(page_title="Gemini Scholar Chat", layout="wide")

st.title("💬 Gemini Textbook Assistant")
st.write("A clean, interactive chat interface to break down your engineering PDFs.")

# 1. Sidebar for Document Settings
with st.sidebar:
    st.header("📚 Document Library")
    uploaded_file = st.file_uploader("Upload your CSE textbook here, yo:", type=["pdf"])
    st.write("---")
    page_num = st.number_input("Target Page for Context", min_value=1, value=1, step=1)

# Initialize beautiful chat history in session state so it doesn't vanish
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat bubbles from history on every rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 2. Check if file is uploaded before letting them chat
if uploaded_file is not None:
    
    # Sleek bottom-pinned chat input bar (Just like ChatGPT, man!)
    if prompt := st.chat_input("Ask anything about this page..."):
        
        # Display user's question instantly in a user speech bubble
        with st.chat_message("user"):
            st.markdown(prompt)
        # Record it to history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Process the page data to feed Gemini
        with st.spinner("Thinking..."):
            try:
                with pdfplumber.open(uploaded_file) as pdf:
                    if int(page_num) <= len(pdf.pages):
                        page = pdf.pages[int(page_num) - 1]
                        page_text = page.extract_text()
                        if not page_text:
                            page_text = "[This page appears to be a raw scan or empty text]"
                    else:
                        page_text = f"[Error: Target page {page_num} exceeds PDF page count]"

                # Fire the request to Gemini
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=[
                        f"Context from Textbook Page {page_num}:\n{page_text}",
                        f"User Question: {prompt}"
                    ]
                )
                
                # Display Gemini's response in an assistant speech bubble
                with st.chat_message("assistant"):
                    st.markdown(response.text)
                # Record assistant response to history
                st.session_state.messages.append({"role": "assistant", "content": response.text})

            except Exception as e:
                st.error(f"Something broke: {e}")
else:
    # Notice banner telling them to upload a file first
    st.info("👈 Drop your PDF in the sidebar layout to kick off the chat workspace, man.")