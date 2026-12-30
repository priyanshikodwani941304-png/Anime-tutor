import streamlit as st
import ollama  # AI connection intentionally left unchanged for now
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone
from supabase import create_client


# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AnimeTutor",
    page_icon="📚",
    layout="wide"
)

MODEL = "llama3.2"

BASE_DIR = Path(__file__).parent
ASSET_DIR = BASE_DIR / "assets"

AKARI_IMAGE = ASSET_DIR / "akari.png"
MIZUKI_IMAGE = ASSET_DIR / "mizuki.png"
REPORT_FILE = BASE_DIR / "reports.txt"


# ==========================================
# SUPABASE CONNECTION
# ==========================================

@st.cache_resource
def get_supabase_client():
    """Create one reusable Supabase client from Streamlit secrets."""
    supabase_url = st.secrets["SUPABASE_URL"]
    supabase_key = st.secrets["SUPABASE_KEY"]
    return create_client(supabase_url, supabase_key)


def get_supabase_safely():
    try:
        return get_supabase_client()
    except Exception:
        st.error(
            "Supabase is not configured. Check that SUPABASE_URL and "
            "SUPABASE_KEY are saved in Streamlit Secrets."
        )
        st.stop()


# ==========================================
# CHARACTER ARCHETYPES
# ==========================================

# ==========================================
# CHARACTER ARCHETYPES
# ==========================================

CHARACTERS = {

    "Akari": {
        "archetype": "Tsundere",
        "description": "Proud, competitive and secretly considerate.",
        "emoji": "🌸",
        "color": "#ff8fab",
        "image": AKARI_IMAGE,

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
Do not constantly mention your personality.
"""
    },

    "Mizuki": {
        "archetype": "Kuudere",
        "description": "Calm, intelligent, observant and quietly caring.",
        "emoji": "❄️",
        "color": "#8ecae6",
        "image": MIZUKI_IMAGE,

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
Do not constantly mention your personality.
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
        "dark_mode": False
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
# AUTHENTICATION AND CLOUD CHAT STORAGE
# ==========================================

def initialize():
    defaults = {
        "page": "Home",
        "character": None,
        "chat_id": None,
        "messages": [],
        "dark_mode": False,
        "user": None,
        "access_token": None,
        "refresh_token": None,
        "history": {},
        "history_loaded": False,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def set_authenticated_user(user, session):
    st.session_state.user = user
    st.session_state.access_token = session.access_token
    st.session_state.refresh_token = session.refresh_token
    st.session_state.history = {}
    st.session_state.history_loaded = False
    st.session_state.page = "Home"


def restore_auth_session(supabase):
    """Restore the Supabase session held in this Streamlit browser session."""
    if st.session_state.user and st.session_state.access_token and st.session_state.refresh_token:
        try:
            result = supabase.auth.set_session(
                st.session_state.access_token,
                st.session_state.refresh_token
            )
            if getattr(result, "user", None):
                st.session_state.user = result.user
                if getattr(result, "session", None):
                    st.session_state.access_token = result.session.access_token
                    st.session_state.refresh_token = result.session.refresh_token
                return True
        except Exception:
            pass

    st.session_state.user = None
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.history = {}
    st.session_state.history_loaded = False
    return False


def load_history_from_cloud(supabase):
    user_id = st.session_state.user.id
    try:
        result = (
            supabase.table("student_data")
            .select("chat_history")
            .eq("user_id", user_id)
            .limit(1)
            .execute()
        )
        rows = result.data or []
        if rows and isinstance(rows[0].get("chat_history"), dict):
            st.session_state.history = rows[0]["chat_history"]
        else:
            st.session_state.history = {}
        st.session_state.history_loaded = True
    except Exception as error:
        st.error("Could not load your cloud chat history.")
        st.caption(str(error))
        st.session_state.history = {}
        st.session_state.history_loaded = False


def save_history():
    """Save only the signed-in student's chat history to their own row."""
    if not st.session_state.user:
        return

    supabase = get_supabase_safely()
    payload = {
        "user_id": st.session_state.user.id,
        "progress": {},
        "chat_history": st.session_state.history,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    try:
        supabase.table("student_data").upsert(
            payload,
            on_conflict="user_id"
        ).execute()
    except Exception as error:
        st.error("Your chat could not be saved to the cloud.")
        st.caption(str(error))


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


def render_auth_page(supabase):
    st.title("📚 AnimeTutor")
    st.subheader("Your learning space")
    st.write("Create an account or log in to keep your chats saved to your account.")

    signup_tab, login_tab = st.tabs(["Create account", "Log in"])

    with signup_tab:
        with st.form("signup_form"):
            signup_email = st.text_input("Email address", key="signup_email")
            signup_password = st.text_input(
                "Password", type="password", key="signup_password"
            )
            signup_confirm = st.text_input(
                "Confirm password", type="password", key="signup_confirm"
            )
            signup_submit = st.form_submit_button("Create account", use_container_width=True)

        if signup_submit:
            email = signup_email.strip()
            if not email or not signup_password:
                st.warning("Enter your email address and password.")
            elif signup_password != signup_confirm:
                st.warning("The passwords do not match.")
            elif len(signup_password) < 8:
                st.warning("Use a password with at least 8 characters.")
            else:
                try:
                    result = supabase.auth.sign_up({
                        "email": email,
                        "password": signup_password,
                    })
                    if result.session and result.user:
                        set_authenticated_user(result.user, result.session)
                        st.success("Account created. You are now logged in.")
                        st.rerun()
                    else:
                        st.success(
                            "Account created. Check your email for a verification "
                            "message, then log in here."
                        )
                except Exception as error:
                    st.error("Account creation failed.")
                    st.caption(str(error))

    with login_tab:
        with st.form("login_form"):
            login_email = st.text_input("Email address", key="login_email")
            login_password = st.text_input(
                "Password", type="password", key="login_password"
            )
            login_submit = st.form_submit_button("Log in", use_container_width=True)

        if login_submit:
            try:
                result = supabase.auth.sign_in_with_password({
                    "email": login_email.strip(),
                    "password": login_password,
                })
                if result.user and result.session:
                    set_authenticated_user(result.user, result.session)
                    st.rerun()
                else:
                    st.error("Login did not return an active session. Check your email verification.")
            except Exception:
                st.error("Login failed. Check your email, password, and email verification.")

    st.caption("Your password is handled by Supabase Authentication. AnimeTutor does not store it in its database.")


def logout(supabase):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass
    for key in ["user", "access_token", "refresh_token"]:
        st.session_state[key] = None
    st.session_state.history = {}
    st.session_state.history_loaded = False
    st.session_state.messages = []
    st.session_state.chat_id = None
    st.session_state.character = None
    st.session_state.page = "Home"
    st.rerun()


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

        .stApp {{
            background-color: {background};
            color: {text};
        }}

        .stApp p,
        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp label {{
            color: {text};
        }}

        [data-testid="stSidebar"] {{
            background-color: {secondary};
        }}

        [data-testid="stSidebar"] * {{
            color: {text} !important;
        }}

        .character-card {{
            background-color: {secondary};
            color: {text} !important;
            padding: 25px;
            border-radius: 15px;
            border: 1px solid {border};
            margin-bottom: 15px;
            transition: 0.25s ease;
        }}

        .character-card:hover {{
            transform: translateY(-5px);
            background-color: {card_hover};
            box-shadow: 0 10px 25px rgba(0,0,0,0.2);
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

        .stButton button {{
            background-color: {button_background} !important;
            color: {text} !important;
            border: 1px solid {border} !important;
            border-radius: 10px !important;
            transition: 0.2s ease;
        }}

        .stButton button:hover {{
            background-color: {card_hover} !important;
            transform: translateY(-2px);
        }}

        [data-testid="stChatMessage"] {{
            background-color: {secondary} !important;
            border-radius: 12px;
        }}

        [data-testid="stChatMessage"] p {{
            color: {text} !important;
        }}

        [data-testid="stChatInput"] textarea {{
            color: {text} !important;
            -webkit-text-fill-color: {text} !important;
            caret-color: {text} !important;
            background-color: {secondary} !important;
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
        user = st.session_state.user
        email = getattr(user, "email", "Student")
        student_id = str(user.id).split("-")[0].upper()
        st.caption(f"Signed in: {email}")
        st.caption(f"Student ID: {student_id}")
        if st.button("Log out", use_container_width=True):
            logout(get_supabase_safely())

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
# CHARACTER IMAGE
# ==========================================
def show_character_image(character_name):

    image_path = CHARACTERS[character_name]["image"]

    if image_path.exists():

        st.image(
            str(image_path),
            width=150
        )

    else:

        st.write(CHARACTERS[character_name]["emoji"])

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

        show_character_image("Akari")

        st.markdown("""
        <div class="character-title">
            🌸 Akari
        </div>

        <p><b>Tsundere</b></p>

        <p class="character-description">
            Competitive, stubborn and secretly considerate.
            She might tease you, but she wants you to succeed.
        </p>
        """, unsafe_allow_html=True)

        if st.button(
            "Talk to Akari",
            key="akari_button",
            use_container_width=True
        ):
            create_chat("Akari")
            st.rerun()

    with col2:

        show_character_image("Mizuki")

        st.markdown("""
        <div class="character-title">
            ❄️ Mizuki
        </div>

        <p><b>Kuudere</b></p>

        <p class="character-description">
            Calm, intelligent and observant.
            She prefers logic, but quietly cares about your progress.
        </p>
        """, unsafe_allow_html=True)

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

    # Display previous messages

    for message in st.session_state.messages:

        role = message.get("role", "assistant")
        content = message.get("content", "")

        if role == "assistant":

            with st.chat_message(
                "assistant",
                avatar=str(CHARACTERS[character_name]["image"])
            ):
                st.markdown(content)

        elif role == "user":

            with st.chat_message("user"):
                st.markdown(content)

    # User input

    user_input = st.chat_input(
        f"Message {character_name}..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        update_chat_history()

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message(
            "assistant",
            avatar=str(CHARACTERS[character_name]["image"])
        ):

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

        description = st.text_area(
            "Describe the problem"
        )

        submitted = st.form_submit_button(
            "Submit Report"
        )

        if submitted:

            if description.strip():

                try:

                    with open(
                        REPORT_FILE,
                        "a",
                        encoding="utf-8"
                    ) as file:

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
supabase = get_supabase_safely()

if st.session_state.user:
    restore_auth_session(supabase)

if not st.session_state.user:
    render_auth_page(supabase)
    st.stop()

if not st.session_state.history_loaded:
    load_history_from_cloud(supabase)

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
