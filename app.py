
import streamlit as st
import sqlite3
import uuid
from datetime import datetime
from Langchain import ask_agent

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart AI Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "chat_history.db"


# ==========================================
# DATABASE
# ==========================================

def get_connection():
    return sqlite3.connect(DB_NAME)


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id TEXT PRIMARY KEY,
            title TEXT,
            created_at TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT,
            role TEXT,
            content TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def create_chat(first_message):
    chat_id = str(uuid.uuid4())
    title = first_message[:35]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO chats VALUES (?, ?, ?)",
        (chat_id, title, datetime.now().isoformat())
    )

    conn.commit()
    conn.close()

    return chat_id


def save_message(chat_id, role, content):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO messages
        (chat_id, role, content, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        chat_id,
        role,
        content,
        datetime.now().isoformat()
    ))

    conn.commit()
    conn.close()


def get_all_chats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title
        FROM chats
        ORDER BY created_at DESC
    """)

    chats = cursor.fetchall()
    conn.close()

    return chats


def get_chat_messages(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content
        FROM messages
        WHERE chat_id = ?
        ORDER BY id ASC
    """, (chat_id,))

    messages = cursor.fetchall()
    conn.close()

    return [
        {"role": role, "content": content}
        for role, content in messages
    ]


def delete_chat(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM messages WHERE chat_id = ?",
        (chat_id,)
    )

    cursor.execute(
        "DELETE FROM chats WHERE id = ?",
        (chat_id,)
    )

    conn.commit()
    conn.close()


def clear_all_chats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM messages")
    cursor.execute("DELETE FROM chats")

    conn.commit()
    conn.close()


# Initialize database
initialize_database()


# ==========================================
# SESSION STATE
# ==========================================

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #212121;
    color: #ececec;
}

.block-container {
    max-width: 900px;
    padding-top: 1.5rem;
    padding-bottom: 6rem;
}

section[data-testid="stSidebar"] {
    background-color: #171717;
    border-right: 1px solid #303030;
}

.stButton > button {
    background-color: transparent;
    color: #ececec;
    border: 1px solid #444;
    border-radius: 10px;
    text-align: left;
}

.stButton > button:hover {
    background-color: #303030;
    border-color: #777;
}

[data-testid="stChatMessage"] {
    background-color: transparent;
    border: none;
    padding: 12px 8px;
}

.welcome-title {
    text-align: center;
    font-size: 30px;
    font-weight: 600;
    color: #ececec;
    margin-top: 100px;
    margin-bottom: 20px;
}

.welcome-subtitle {
    text-align: center;
    color: #999;
    font-size: 15px;
    margin-bottom: 30px;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 🤖 Smart AI Agent")
    st.caption("Your Personal AI Assistant")

    st.divider()

    # NEW CHAT
    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.current_chat_id = None
        st.session_state.messages = []
        st.session_state.pending_prompt = None

        st.rerun()

    # CLEAR CURRENT CHAT
    if st.button("🗑️ Clear Chat", use_container_width=True):

        if st.session_state.current_chat_id:
            delete_chat(st.session_state.current_chat_id)

        st.session_state.current_chat_id = None
        st.session_state.messages = []
        st.session_state.pending_prompt = None

        st.rerun()

    st.divider()

    # CHAT HISTORY
    st.markdown("### 💬 Chat History")

    all_chats = get_all_chats()

    if not all_chats:

        st.caption("No previous conversations yet.")

    else:

        for chat_id, title in all_chats:

            is_current = (
                chat_id == st.session_state.current_chat_id
            )

            button_label = (
                "● " if is_current else "💬 "
            ) + title

            if st.button(
                button_label,
                key=f"history_{chat_id}",
                use_container_width=True
            ):

                st.session_state.current_chat_id = chat_id

                st.session_state.messages = get_chat_messages(
                    chat_id
                )

                st.session_state.pending_prompt = None

                st.rerun()

    st.divider()

    # DELETE ALL HISTORY
    with st.expander("⚙️ More Settings"):

        st.caption("Permanently delete all saved conversations.")

        if st.button(
            "Delete All Chat History",
            use_container_width=True
        ):

            clear_all_chats()

            st.session_state.current_chat_id = None
            st.session_state.messages = []
            st.session_state.pending_prompt = None

            st.rerun()

    st.divider()

    # AVAILABLE TOOLS
    st.markdown("### 🛠️ Available Tools")

    st.markdown("""
    - 🧮 Calculator
    - 🐍 Python REPL
    - 📚 Wikipedia
    - 🌤️ Weather
    - 🔢 Word Count
    - 🔎 Web Search
    """)

    st.divider()

    st.caption("Powered by LangChain + Groq")


# ==========================================
# MAIN HEADER
# ==========================================

col1, col2 = st.columns([5, 1])

with col1:
    st.markdown("### 🤖 Smart AI Agent")

with col2:
    st.caption("● Online")

st.divider()


# ==========================================
# WELCOME SCREEN
# ==========================================

if not st.session_state.messages:

    st.markdown(
        '<div class="welcome-title">'
        'What can I help you with?'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="welcome-subtitle">'
        'Ask me anything. I can calculate, code, search and more.'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🧮 Calculate 125 × 8",
            use_container_width=True
        ):

            st.session_state.pending_prompt = "Calculate 125 * 8."
            st.rerun()

        if st.button(
            "🐍 Generate Fibonacci Series",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Use Python to generate Fibonacci series for 10 terms."
            )
            st.rerun()

    with col2:

        if st.button(
            "🌤️ Check Hyderabad Weather",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Get the current weather in Hyderabad."
            )
            st.rerun()

        if st.button(
            "📚 Explain Artificial Intelligence",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Explain Artificial Intelligence."
            )
            st.rerun()


# ==========================================
# DISPLAY CHAT MESSAGES
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(
        message["role"],
        avatar="🧑" if message["role"] == "user" else "🤖"
    ):

        st.markdown(message["content"])


# ==========================================
# CHAT INPUT
# ==========================================

prompt = st.chat_input("Message Smart AI Agent...")

if st.session_state.pending_prompt is not None:

    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None


# ==========================================
# AI RESPONSE
# ==========================================

if prompt:

    # Create new conversation
    if st.session_state.current_chat_id is None:

        st.session_state.current_chat_id = create_chat(prompt)

    chat_id = st.session_state.current_chat_id

    # Save user message
    save_message(chat_id, "user", prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user", avatar="🧑"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant", avatar="🤖"):

        with st.spinner("Thinking..."):

            try:
                response = ask_agent(prompt)

                if not response:
                    response = "Sorry, I couldn't generate a response."

            except Exception as e:
                response = f"Error: {str(e)}"

            st.markdown(response)

    # Save AI response
    save_message(chat_id, "assistant", response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    st.rerun()
