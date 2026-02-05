import os
import streamlit as st
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage, AssistantMessage
from azure.core.credentials import AzureKeyCredential

# Configuration
endpoint = "https://models.github.ai/inference"
model_name = "gpt-4o-mini"
token = os.environ.get("GITHUB_TOKEN")

if not token:
    st.error("GITHUB_TOKEN environment variable is not set.")
    st.stop()

# Initialize Client
client = ChatCompletionsClient(
    endpoint=endpoint,
    credential=AzureKeyCredential(token),
)

st.title("Interactive Chatbot")

# Initialize session state for messages if not already present
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are a helpful assistant."}
    ]

# Display all messages from history (except system message)
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Say something..."):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Add to history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Prepare messages for API call
    api_messages = []
    for msg in st.session_state.messages:
        if msg["role"] == "system":
            api_messages.append(SystemMessage(content=msg["content"]))
        elif msg["role"] == "user":
            api_messages.append(UserMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            api_messages.append(AssistantMessage(content=msg["content"]))

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = client.complete(
                    messages=api_messages,
                    model=model_name,
                    temperature=1.0,
                    top_p=1.0,
                    max_tokens=1000,
                )
                response_text = response.choices[0].message.content
                st.markdown(response_text)
                
                # Add assistant response to history
                st.session_state.messages.append({"role": "assistant", "content": response_text})
            except Exception as e:
                st.error(f"An error occurred: {e}")
