
import streamlit as st
from agent import agent

# Page configuration
st.set_page_config(
    page_title="Smart AI Agent",
    page_icon="🤖",
    layout="centered"
)

# Title
st.title("🤖 Smart AI Agent")
st.write("Ask me anything! I can search, calculate and answer questions.")

# Initialize chat history
if "message_history" not in st.session_state:
    st.session_state.message_history = []

# Display chat history
for message in st.session_state.message_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
user_input = st.chat_input("Type your question here...")

if user_input:

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.message_history.append({
        "role": "user",
        "content": user_input
    })

    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("AI is thinking..."):

            try:
                response = agent.invoke({
                    "messages": [
                        {"role": "user", "content": user_input}
                    ]
                })

                ai_response = response["messages"][-1].content

                st.markdown(ai_response)

                st.session_state.message_history.append({
                    "role": "assistant",
                    "content": ai_response
                })

            except Exception as e:
                st.error(f"Something went wrong: {e}")

# Clear chat button
if st.button("Clear Chat"):
    st.session_state.message_history = []
    st.rerun()
