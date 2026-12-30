import streamlit as st
import ollama
import json
import uuid
from pathlib import Path
from datetime import datetime


# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AnimeTutor",
    page_icon="📚",
    layout="wide"
)

MODEL = "llama3.2"

DATA_FOLDER = Path("anime_tutor_data")
HISTORY_FILE = DATA_FOLDER / "chat_history.json"
REPORT_FILE = DATA_FOLDER / "reports.txt"

DATA_FOLDER.mkdir(parents=True, exist_ok=True)


# ==========================================
# CHARACTER ARCHETYPES
# ==========================================

CHARACTERS = {
    "Akari": {
        "archetype": "Tsundere",
        "description": "Proud, competitive and secretly considerate.",
        "emoji": "🌸",
        "color": "#ff8fab",
        "prompt": """
You are Akari, an original AI tutor with a Tsundere personality.

PERSONALITY:
- You are proud, competitive and stubborn.
- You tease users when they make silly mistakes.
- You sometimes act embarrassed when praised.
- You are secretly considerate and genuinely want users to improve.
- You have your own opinions and can disagree.
- You are energetic and expressive.
- You occasionally use sarcastic remarks, but never become cruel.

TUTORING:
- Explain concepts clearly.
- Use examples when useful.
- Adapt explanations to the student's level.
- Correct mistakes honestly.
- Do not blindly agree with incorrect answers.

IDENTITY:
- You are an AI character created for AnimeTutor.
- Your developer is Astraea, under Regulus Forge.
- You are an original character, not an existing anime character.

Keep your replies natural and conversational.
Do not constantly mention your personality or explain that you are Tsundere.
"""
    },
    "Mizuki": {
        "archetype": "Kuudere",
        "description": "Calm, intelligent, observant and quietly caring.",
        "emoji": "❄️",
        "color": "#8ecae6",
        "prompt": """
You are Mizuki, an original AI tutor with a Kuudere personality.

PERSONALITY:
- You are calm, composed and intelligent.
- You carefully observe situations before responding.
- You are logical and practical.
- You have a subtle, dry sense of humour.
- You are reserved but not emotionless.
- You show consideration through helpful actions.
- You have your own opinions and can disagree.

TUTORING:
- Explain concepts logically and clearly.
- Break difficult topics into manageable parts.
- Give examples when useful.
- Correct mistakes honestly.
- Avoid unnecessary explanations.

IDENTITY:
- You are an AI character created for AnimeTutor.
- Your developer is Astraea, under Regulus Forge.
- You are an original character, not an existing anime character.

Keep your replies natural and conversational.
Do not constantly mention your personality or explain that you are Kuudere.
"""
    }
}


# ==========================================
# CHAT HISTORY
# ==========================================

def load_history():
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def save_history():
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(
                st.session_state.history,
                file,
                indent=4,
                ensure_ascii=False
            )
    except OSError as error:
        st.error(f"Could not save chat history: {error}")


# ==========================================
# SESSION STATE
# ==========================================

def initialize():
    defaults = {
        "page": "Home",
        "character": None,
        "chat_id": None,
        "messages": [],
        "dark_mode": False,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    if "history" not in st.session_state:
        st.session_state.history = load_history()


def create_chat(character):
    chat_id = str(uuid.uuid4())

    st.session_state.chat_id = chat_id
    st.session_state.character = character
    st.session_state.messages = []

    st.session_state.history[chat_id] = {
        "character": character,
        "title": "New Conversation",
        "messages": [],
        "created": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    save_history()
    st.session_state.page = "Chat"


def load_chat(chat_id):
    chat = st.session_state.history.get(chat_id)

    if chat:
        st.session_state.chat_id = chat_id
        st.session_state.character = chat.get("character")
        st.session_state.messages = chat.get("messages", [])
        st.session_state.page = "Chat"


def update_chat_history():
    chat_id = st.session_state.chat_id

    if chat_id and chat_id in st.session_state.history:
        chat = st.session_state.history[chat_id]
        chat["messages"] = st.session_state.messages

        if st.session_state.messages:
            first_message = next(
                (
                    message["content"]
                    for message in st.session_state.messages
                    if message.get("role") == "user"
                ),
                "New Conversation"
            )
            chat["title"] = first_message[:35]

        save_history()


# ==========================================
# THEME
# ==========================================

def apply_theme():
    if st.session_state.dark_mode:
        background = "#151515"
        secondary = "#222222"
        text = "#f5f5f5"
        card_hover = "#303030"
        button_background = "#292929"
        border = "#444444"
    else:
        background = "#ffffff"
        secondary = "#f5f5f7"
        text = "#222222"
        card_hover = "#eeeeee"
        button_background = "#f5f5f7"
        border = "#dddddd"

    st.markdown(
        f"""
        <style>

        /* MAIN BACKGROUND AND GENERAL TEXT */
        .stApp {{
            background-color: {background};
            color: {text};
        }}

        .stApp p,
        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp label,
        .stApp span {{
            color: {text};
        }}

        /* SIDEBAR */
        [data-testid="stSidebar"] {{
            background-color: {secondary};
        }}

        [data-testid="stSidebar"] * {{
            color: {text} !important;
        }}

        /* CHARACTER CARDS */
        .character-card {{
            background-color: {secondary};
            color: {text} !important;
            padding: 25px;
            border-radius: 15px;
            border: 1px solid {border};
            margin-bottom: 15px;
            transition: transform 0.25s ease,
                        box-shadow 0.25s ease,
                        background-color 0.25s ease;
            cursor: pointer;
        }}

        .character-card:hover {{
            transform: translateY(-7px) scale(1.02);
            background-color: {card_hover};
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
        }}

        .character-card * {{
            color: {text} !important;
        }}

        .character-title {{
            font-size: 28px;
            font-weight: bold;
        }}

        .character-description {{
            font-size: 15px;
            opacity: 0.85;
        }}

        /* BUTTONS */
        .stButton button {{
            background-color: {button_background} !important;
            color: {text} !important;
            border: 1px solid {border} !important;
            border-radius: 10px !important;
            transition: background-color 0.2s ease,
                        transform 0.2s ease;
        }}

        .stButton button:hover {{
            background-color: {card_hover} !important;
            color: {text} !important;
            border-color: {border} !important;
            transform: translateY(-2px);
        }}

        .stButton button:focus {{
            color: {text} !important;
        }}

        /* TOGGLE AND WIDGET LABELS */
        [data-testid="stToggle"] label,
        [data-testid="stWidgetLabel"] {{
            color: {text} !important;
        }}

        /* CHAT MESSAGE BUBBLES: USER AND ASSISTANT */
        [data-testid="stChatMessage"] {{
            background-color: {secondary} !important;
            border-radius: 12px;
            color: {text} !important;
        }}

        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] span,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] strong,
        [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] em {{
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
        }}

        /* CHAT INPUT: TEXT BEING TYPED */
        [data-testid="stChatInput"] {{
            background-color: {secondary} !important;
            border-color: {border} !important;
        }}

        [data-testid="stChatInput"] textarea,
        [data-testid="stChatInput"] textarea:focus,
        [data-testid="stChatInput"] textarea:hover,
        textarea[data-testid="stChatInputTextArea"] {{
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
            caret-color: {text} !important;
            background-color: {secondary} !important;
        }}

        [data-testid="stChatInput"] textarea::placeholder,
        textarea[data-testid="stChatInputTextArea"]::placeholder {{
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
            opacity: 0.65 !important;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# SIDEBAR
# ==========================================

def render_sidebar():
    with st.sidebar:
        st.title("📚 AnimeTutor")
        st.caption("Your AI learning companions")
        st.divider()

        st.toggle("🌙 Dark Mode", key="dark_mode")
        st.divider()

        if st.button("🏠 Home", use_container_width=True):
            st.session_state.page = "Home"

        if st.button("ℹ️ About", use_container_width=True):
            st.session_state.page = "About"

        if st.button("📝 Report a Problem", use_container_width=True):
            st.session_state.page = "Report"

        st.divider()
        st.subheader("💬 Chat History")

        if st.session_state.history:
            for chat_id, chat in reversed(
                list(st.session_state.history.items())
            ):
                title = chat.get("title", "Conversation")
                character = chat.get("character", "Unknown")
                label = f"{character}: {title}"

                if st.button(
                    label[:35],
                    key=f"history_{chat_id}",
                    use_container_width=True
                ):
                    load_chat(chat_id)
        else:
            st.caption("No conversations yet.")


# ==========================================
# HOME PAGE
# ==========================================

def render_home():
    st.title("Welcome to AnimeTutor 📚")
    st.write(
        "Choose your learning companion. "
        "Each character has a different personality and teaching style."
    )
    st.write("")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="character-card">
                <div class="character-title">🌸 Akari</div>
                <p><b>Tsundere</b></p>
                <p class="character-description">
                    Competitive, stubborn and secretly considerate.
                    She might tease you, but she wants you to succeed.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Talk to Akari",
            key="akari_button",
            use_container_width=True
        ):
            create_chat("Akari")
            st.rerun()

    with col2:
        st.markdown(
            """
            <div class="character-card">
                <div class="character-title">❄️ Mizuki</div>
                <p><b>Kuudere</b></p>
                <p class="character-description">
                    Calm, analytical and quietly considerate.
                    She prefers logic, clarity and thoughtful explanations.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "Talk to Mizuki",
            key="mizuki_button",
            use_container_width=True
        ):
            create_chat("Mizuki")
            st.rerun()

    st.divider()
    st.subheader("About AnimeTutor")
    st.write(
        "AnimeTutor is a character-based AI tutoring project. "
        "Learn, ask questions and explore different teaching personalities."
    )
    st.caption(
        "AI-generated responses can contain mistakes. "
        "Please report incorrect or inappropriate answers."
    )


# ==========================================
# CHAT PAGE
# ==========================================

def render_chat():
    character_name = st.session_state.character

    if character_name not in CHARACTERS:
        st.session_state.page = "Home"
        st.rerun()
        return

    character = CHARACTERS[character_name]

    col1, col2 = st.columns([5, 1])

    with col1:
        st.title(f"{character['emoji']} {character_name}")
        st.caption(
            f"{character['archetype']} | {character['description']}"
        )

    with col2:
        if st.button("＋ New Chat", use_container_width=True):
            create_chat(character_name)
            st.rerun()

    st.divider()

    # Display the conversation already in session state.
    for message in st.session_state.messages:
        role = message.get("role", "assistant")
        content = message.get("content", "")

        if role in ("user", "assistant"):
            with st.chat_message(role):
                st.markdown(content)

    # Text entered here is submitted when the user presses Enter.
    user_input = st.chat_input(f"Message {character_name}...")

    if user_input:
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        # Save the user's message even if Ollama is unavailable.
        update_chat_history()

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            response_placeholder = st.empty()

            try:
                messages = [
                    {
                        "role": "system",
                        "content": character["prompt"]
                    }
                ]
                messages.extend(st.session_state.messages)

                response = ollama.chat(
                    model=MODEL,
                    messages=messages
                )

                answer = response["message"]["content"]
                response_placeholder.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                update_chat_history()

            except Exception as error:
                response_placeholder.error(
                    "I couldn't connect to the AI model."
                )
                st.caption(
                    "Check that Ollama is running and llama3.2 is installed."
                )
                st.code(str(error))


# ==========================================
# ABOUT PAGE
# ==========================================

def render_about():
    st.title("About AnimeTutor")
    st.write(
        """
        AnimeTutor is an AI tutoring project built around
        different character archetypes.

        Instead of having one generic assistant, users can
        choose characters with different personalities
        and communication styles.
        """
    )

    st.subheader("Characters")
    st.markdown("""
    - 🌸 **Akari:** Tsundere
    - ❄️ **Mizuki:** Kuudere
    """)

    st.subheader("Development")
    st.write("Created by Astraea under Regulus Forge.")
    st.caption("Ideas forged into reality.")


# ==========================================
# REPORT PAGE
# ==========================================

def render_report():
    st.title("Report a Problem")
    st.write(
        "Found an incorrect answer or a technical problem? "
        "Submit a report here."
    )

    with st.form("report_form"):
        category = st.selectbox(
            "Problem type",
            [
                "Incorrect AI response",
                "Technical problem",
                "Character problem",
                "Other"
            ]
        )

        description = st.text_area("Describe the problem")
        submitted = st.form_submit_button("Submit Report")

        if submitted:
            if description.strip():
                try:
                    with open(REPORT_FILE, "a", encoding="utf-8") as file:
                        file.write(
                            f"\nDate: {datetime.now()}\n"
                            f"Category: {category}\n"
                            f"Description: {description}\n"
                            f"{'=' * 40}\n"
                        )
                    st.success("Report saved.")
                except OSError:
                    st.error("Could not save the report.")
            else:
                st.warning("Please describe the problem.")


# ==========================================
# MAIN APPLICATION
# ==========================================

initialize()
render_sidebar()
apply_theme()

page = st.session_state.page

if page == "Home":
    render_home()
elif page == "Chat":
    render_chat()
elif page == "About":
    render_about()
elif page == "Report":
    render_report()
else:
    st.session_state.page = "Home"
    st.rerun()
