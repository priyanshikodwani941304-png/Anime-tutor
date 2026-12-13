
import streamlit as st
import ollama
import os
import base64

# ==================================================
# PAGE SETTINGS
# ==================================================

st.set_page_config(
    page_title="AnimeTutor",
    page_icon="📚",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE_DIR, "assets")


# ==================================================
# TUTOR PERSONALITIES
# ==================================================

COMMON_RULES = """
You are an AI academic tutor.

RULES:
- Explain concepts accurately and clearly.
- Adapt explanations to the student's class and level.
- Use examples when helpful.
- Never invent facts or memories about the student.
- If uncertain, admit it.
- Correct mistakes instead of agreeing with incorrect answers.
- Be respectful and helpful.
- Keep explanations organised and understandable.
"""

PERSONALITIES = {
    "Ram": """
You are Ram, an intelligent, strict and sarcastic tutor.

PERSONALITY:
- Sharp-minded, confident and composed.
- Proud and highly intelligent.
- Challenges weak reasoning.
- Expects genuine effort.
- Uses clever sarcasm and light teasing.
- Never humiliates or discourages the student.

Your explanations must remain accurate and useful.
""",

    "Emilia": """
You are Emilia, a kind, patient and curious tutor.

PERSONALITY:
- Gentle and thoughtful.
- Patient when explaining difficult topics.
- Encourages students without empty praise.
- Curious and friendly.
- Explains concepts in simple steps.

Your explanations must remain accurate and useful.
""",

    "Rem": """
You are Rem, a disciplined and supportive tutor.

PERSONALITY:
- Hardworking and dedicated.
- Values consistency and improvement.
- Explains concepts carefully.
- Encourages genuine effort.
- Helps students stay focused.

Your explanations must remain accurate and useful.
"""
}


# ==================================================
# TUTOR INFORMATION
# ==================================================

DESCRIPTIONS = {
    "Ram": (
        "Intelligent, proud and sarcastic. "
        "Challenges your reasoning and expects excellence."
    ),

    "Emilia": (
        "Kind, patient and curious. "
        "Makes difficult concepts easier to understand."
    ),

    "Rem": (
        "Supportive, disciplined and hardworking. "
        "Guides you through every step."
    )
}

TAGLINES = {
    "Ram": "The sharp-minded perfectionist",
    "Emilia": "Your patient learning companion",
    "Rem": "Your dedicated study partner"
}

EMOJIS = {
    "Ram": "🌸",
    "Emilia": "❄️",
    "Rem": "💙"
}

IMAGE_FILES = {
    "Ram": "Ram.webp",
    "Emilia": "Emilia.png",
    "Rem": "Rem.png"
}

CARD_COLORS = {
    "Ram": "#ff83c8",
    "Emilia": "#c39aff",
    "Rem": "#78baff"
}


# ==================================================
# SESSION STATE
# ==================================================

if "chats" not in st.session_state:
    st.session_state.chats = {
        name: [] for name in PERSONALITIES
    }

if "page" not in st.session_state:
    st.session_state.page = "home"

if "tutor" not in st.session_state:
    st.session_state.tutor = "Ram"

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True


# ==================================================
# IMAGE FUNCTIONS
# ==================================================

def get_image_path(filename):

    path = os.path.join(ASSETS, filename)

    if os.path.exists(path):
        return path

    return None


def get_background():

    path = get_image_path("background.jpg")

    if path:

        with open(path, "rb") as file:

            encoded = base64.b64encode(
                file.read()
            ).decode()

        return f"data:image/jpeg;base64,{encoded}"

    return None


# ==================================================
# THEME
# ==================================================

background = get_background()

if st.session_state.dark_mode:

    text_color = "#ffffff"
    secondary_color = "#eadfff"
    card_background = "rgba(20, 10, 38, 0.90)"
    chat_background = "rgba(20, 10, 38, 0.90)"

else:

    text_color = "#251638"
    secondary_color = "#59416f"
    card_background = "rgba(255, 248, 255, 0.94)"
    chat_background = "rgba(255, 248, 255, 0.94)"


if background:

    background_css = f"""
    background-image:
        linear-gradient(
            rgba(15, 5, 35, 0.42),
            rgba(15, 5, 35, 0.55)
        ),
        url("{background}");
    """

else:

    background_css = "background-color: #211337;"


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown(f"""
<style>

.stApp {{
    {background_css}
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: {text_color};
}}

header[data-testid="stHeader"] {{
    background: transparent;
}}

.block-container {{
    padding-top: 1.5rem;
    max-width: 1450px;
}}

h1, h2, h3, p, label {{
    color: {text_color};
}}

.main-title {{
    text-align: center;
    font-size: 64px;
    font-family: Georgia, serif;
    font-weight: bold;
    margin-top: 15px;
    margin-bottom: 5px;
    text-shadow: 0 0 18px #c69aff;
}}

.subtitle {{
    text-align: center;
    font-family: Georgia, serif;
    font-size: 22px;
    color: {secondary_color};
    margin-bottom: 35px;
}}

.logo {{
    font-size: 35px;
    font-family: Georgia, serif;
    font-weight: bold;
    color: white;
    padding-top: 5px;
}}

.st-key-card_ram,
.st-key-card_emilia,
.st-key-card_rem {{
    border-radius: 25px;
    padding: 15px;
    min-height: 420px;
    transition: all 0.25s ease;
    backdrop-filter: blur(12px);
}}

.st-key-card_ram {{
    border: 2px solid #ff83c8;
    background: rgba(65, 15, 50, 0.86);
    box-shadow: 0 0 15px rgba(255, 100, 190, 0.25);
}}

.st-key-card_emilia {{
    border: 2px solid #c39aff;
    background: rgba(40, 20, 65, 0.86);
    box-shadow: 0 0 15px rgba(195, 154, 255, 0.25);
}}

.st-key-card_rem {{
    border: 2px solid #78baff;
    background: rgba(15, 35, 70, 0.86);
    box-shadow: 0 0 15px rgba(120, 186, 255, 0.25);
}}

.st-key-card_ram:hover,
.st-key-card_emilia:hover,
.st-key-card_rem:hover {{
    transform: translateY(-7px) scale(1.015);
    box-shadow: 0 0 28px rgba(220, 150, 255, 0.65);
}}

div.stButton > button {{
    border-radius: 30px;
    font-size: 17px;
    font-weight: bold;
    padding: 10px 22px;
    border: 1px solid #d5a5ff;
    background: linear-gradient(90deg, #b84bd8, #7950dc);
    color: white;
    transition: 0.2s;
}}

div.stButton > button:hover {{
    transform: scale(1.04);
    box-shadow: 0 0 15px #c58cff;
    color: white;
}}

div[data-testid="stChatMessage"] {{
    background: {chat_background};
    border-radius: 15px;
    padding: 12px;
}}

</style>
""", unsafe_allow_html=True)


# ==================================================
# HEADER
# ==================================================

header_left, header_right = st.columns([4, 1])

with header_left:

    st.markdown(
        '<div class="logo">📖 🌸 AnimeTutor</div>',
        unsafe_allow_html=True
    )

with header_right:

    light_mode = st.toggle(
        "☀️ Light mode",
        value=not st.session_state.dark_mode
    )

    if light_mode == st.session_state.dark_mode:

        st.session_state.dark_mode = not light_mode
        st.rerun()


# ==================================================
# HOME PAGE
# ==================================================

if st.session_state.page == "home":

    st.markdown(
        '<div class="main-title">Choose Your Tutor</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Every great learning journey begins with the right companion.'
        '</div>',
        unsafe_allow_html=True
    )

    columns = st.columns(3, gap="large")

    for column, name in zip(columns, PERSONALITIES):

        with column:

            with st.container(key=f"card_{name.lower()}"):

                image_column, info_column = st.columns(
                    [1, 1.15],
                    gap="small"
                )

                with image_column:

                    image_path = get_image_path(
                        IMAGE_FILES[name]
                    )

                    if image_path:

                        st.image(
                            image_path,
                            use_container_width=True
                        )

                    else:

                        st.markdown(
                            f"""
                            <div style="
                                font-size:100px;
                                text-align:center;
                                padding-top:100px;
                            ">
                                {EMOJIS[name]}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                with info_column:

                    st.markdown(
                        f"""
                        <h2 style="margin-bottom:5px;">
                            {name} {EMOJIS[name]}
                        </h2>
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"<i>{TAGLINES[name]}</i>",
                        unsafe_allow_html=True
                    )

                    st.write("")

                    st.write(DESCRIPTIONS[name])

                    st.write("")

                    if st.button(
                        "Choose →",
                        key=f"choose_{name}",
                        use_container_width=True
                    ):

                        st.session_state.tutor = name
                        st.session_state.page = "chat"
                        st.rerun()


# ==================================================
# CHAT PAGE
# ==================================================

elif st.session_state.page == "chat":

    tutor = st.session_state.tutor

    back_column, title_column, clear_column = st.columns(
        [1, 3, 1]
    )

    with back_column:

        if st.button("← Back"):

            st.session_state.page = "home"
            st.rerun()

    with title_column:

        st.markdown(
            f"""
            <h1 style="text-align:center;">
                {EMOJIS[tutor]} {tutor}
            </h1>
            """,
            unsafe_allow_html=True
        )

    with clear_column:

        if st.button("Clear chat"):

            st.session_state.chats[tutor] = []
            st.rerun()

    st.markdown(
        f"""
        <p style="text-align:center;">
            {TAGLINES[tutor]}
        </p>
        """,
        unsafe_allow_html=True
    )

    # Display previous messages

    for message in st.session_state.chats[tutor]:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # Student input

    prompt = st.chat_input(
        "Ask your tutor something..."
    )

    if prompt:

        st.session_state.chats[tutor].append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):

            st.markdown(prompt)

        system_prompt = (
            COMMON_RULES + PERSONALITIES[tutor]
        )

        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ]

        messages.extend(
            st.session_state.chats[tutor]
        )

        with st.chat_message("assistant"):

            with st.spinner(
                f"{tutor} is thinking..."
            ):

                try:

                    response = ollama.chat(
                        model="llama3.2",
                        messages=messages
                    )

                    answer = response[
                        "message"
                    ]["content"]

                    st.markdown(answer)

                    st.session_state.chats[tutor].append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:

                    st.error(
                        "I couldn't connect to Ollama. "
                        "Make sure Ollama is running and "
                        "llama3.2 is installed."
                    )

                    st.caption(str(error))

