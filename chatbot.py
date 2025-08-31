"""
Streamlit Chatbot with Groq LLM
--------------------------------
This app provides a simple chat interface powered by Groq's LLM.
Features:
- User can enter Groq API key via sidebar
- Conversation history is stored in session state
- Supports streaming responses from the model
"""

import streamlit as st
from groq import Groq

# ------------------------
# Page Configuration
# ------------------------
st.set_page_config(page_title="Groq Chatbot", page_icon="🤖", layout="centered")
st.title("🤖 Chat with Groq LLM")

# ------------------------
# Sidebar: API Key Input
# ------------------------
with st.sidebar:
    st.subheader("🔑 API Settings")
    # User enters API key (hidden input)
    api_key = st.text_input("Enter your Groq API Key", type="password")

    # If an API key is provided, create and store a Groq client in session state
    if api_key:
        st.session_state["groq_client"] = Groq(api_key=api_key)

# ------------------------
# Check API Key
# ------------------------
if "groq_client" not in st.session_state:
    # If API key is missing, warn and stop execution
    st.warning("Please enter your Groq API key in the sidebar to start chatting.")
    st.stop()

client = st.session_state["groq_client"]

# ------------------------
# Initialize Chat History
# ------------------------
if "messages" not in st.session_state:
    # Preload conversation with a system role
    st.session_state["messages"] = [
        {"role": "system", "content": "You are a helpful assistant."}
    ]

# ------------------------
# Display Chat History
# ------------------------
for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            st.markdown(msg["content"])

# ------------------------
# Handle User Input
# ------------------------
if prompt := st.chat_input("Type your message..."):
    # 1. Save user message to session state
    st.session_state["messages"].append({"role": "user", "content": prompt})

    # 2. Display user message immediately
    with st.chat_message("user"):
        st.markdown(prompt)

    # 3. Prepare assistant response container
    with st.chat_message("assistant"):
        response = st.empty()  # placeholder for streaming text
        full_response = ""

        # 4. Request model completion (streaming enabled)
        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",   # Groq model name
            messages=st.session_state["messages"],  # entire conversation history
            temperature=1,                # creativity level
            max_completion_tokens=8192,   # response length
            top_p=1,                      # nucleus sampling
            stream=True,                  # enable streaming
        )

        # 5. Stream chunks of text as they arrive
        for chunk in completion:
            delta = chunk.choices[0].delta.content or ""
            full_response += delta
            response.markdown(full_response + "▌")  # cursor while typing

        # 6. Replace with final response (no cursor)
        response.markdown(full_response)

    # 7. Save assistant reply to session state
    st.session_state["messages"].append({"role": "assistant", "content": full_response})
