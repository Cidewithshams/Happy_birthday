
import streamlit as st
from groq import Groq
import numpy as np
import io
import wave
import html

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Cinematic Birthday Surprise",
    page_icon="🎂",
    layout="centered"
)

# ==========================================
# 2. SETTINGS
# ==========================================

st.markdown("""
<style>
.stApp {
    background:
    radial-gradient(circle at top, #29204d, #101225 50%, #050711);
    color: white;
}

h1, h2, h3, p, label {
    color: white !important;
}

.hero {
    background: linear-gradient(145deg, #242044, #090b1c);
    border: 1px solid rgba(215,180,255,.45);
    border-radius: 25px;
    padding: 35px 20px;
    text-align: center;
    box-shadow: 0 0 30px rgba(155,100,255,.2);
    margin: 15px 0;
}

.hero h1 {
    color: #ffe3a3 !important;
    text-shadow: 0 0 18px #9c65ff;
    font-size: clamp(30px, 6vw, 48px);
}

.hero h2 {
    color: #e6c9ff !important;
}

.glow {
    color: #d5a8ff;
    letter-spacing: 4px;
    font-size: 12px;
}

.stButton button {
    border-radius: 12px;
    min-height: 45px;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. SECRET SETTINGS
# ==========================================

def get_secret(key, default=None):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

PASSWORD = str(get_secret("BIRTHDAY_PASSWORD", "1234"))
GROQ_API_KEY = get_secret("GROQ_API_KEY", "")

MODEL = "openai/gpt-oss-120b"

# ==========================================
# 4. SESSION STATE
# ==========================================

defaults = {
    "page": 1,
    "unlocked": False,
    "name": "",
    "sender": "",
    "relation": "",
    "memory": "",
    "letter": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# 5. ORIGINAL BACKGROUND MUSIC
# ==========================================

@st.cache_data
def create_music():

    sample_rate = 22050
    duration = 24

    t = np.linspace(
        0, duration,
        int(sample_rate * duration),
        endpoint=False
    )

    notes = [
        261.63, 329.63, 392.00, 523.25,
        392.00, 329.63, 293.66, 349.23,
        440.00, 523.25, 440.00, 349.23
    ]

    music = np.zeros_like(t)

    for i, freq in enumerate(notes):

        start = int(i * len(t) / len(notes))
        end = int((i + 1) * len(t) / len(notes))

        local_t = t[start:end] - t[start]

        envelope = np.minimum(
            local_t / 0.5,
            np.minimum(
                1,
                (local_t.max() - local_t) / 0.6
            )
        )

        music[start:end] += (
            0.20 * np.sin(2 * np.pi * freq * local_t)
            + 0.08 * np.sin(2 * np.pi * freq * 2 * local_t)
        ) * envelope

    music += 0.035 * np.sin(2 * np.pi * 110 * t)

    fade = np.ones_like(t)

    fade[:sample_rate*2] = np.linspace(
        0, 1, sample_rate*2
    )

    fade[-sample_rate*2:] = np.linspace(
        1, 0, sample_rate*2
    )

    music *= fade
    music /= np.max(np.abs(music)) + 1e-9

    audio = (music * 32767).astype(np.int16)

    buffer = io.BytesIO()

    with wave.open(buffer, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(audio.tobytes())

    return buffer.getvalue()


# ==========================================
# 6. AI BIRTHDAY LETTER
# ==========================================

def generate_letter():

    if not GROQ_API_KEY:
        st.error("Groq API key is missing. Add it in Streamlit Secrets.")
        return

    try:
        client = Groq(api_key=GROQ_API_KEY)

        with st.spinner("Creating your special birthday letter..."):

            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": """
                        You are a professional birthday letter writer.
                        Write a beautiful, meaningful birthday letter.
                        Use the person's name, elegant formatting,
                        and a few emojis.
                        Write around 150 words.
                        Never invent personal memories.
                        Respect the stated relationship.
                        """
                    },
                    {
                        "role": "user",
                        "content": f"""
                        Birthday person: {st.session_state.name}
                        Sender: {st.session_state.sender}
                        Relationship: {st.session_state.relation}
                        Special memory: {st.session_state.memory}

                        Write a personalized birthday letter.
                        """
                    }
                ],
                max_tokens=500
            )

        st.session_state.letter = (
            response.choices[0].message.content
        )

    except Exception as e:
        st.error(f"AI Error: {e}")


# ==========================================
# 7. WEBSITE HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <div class="glow">✦ A NIGHT TO REMEMBER ✦</div>
    <h1>CINEMATIC BIRTHDAY</h1>
    <h2>A Special Experience Made For You</h2>
    <p>Five chapters. One unforgettable surprise.</p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 8. BACKGROUND MUSIC
# ==========================================

st.markdown("### 🎵 Birthday Soundtrack")

st.audio(
    create_music(),
    format="audio/wav"
)

# ==========================================
# 9. PAGE 1 - PASSWORD ENTRY
# ==========================================

if st.session_state.page == 1:

    st.markdown("""
    <div class="hero">
        <div class="glow">A SECRET EXPERIENCE</div>
        <h1>WELCOME</h1>
        <h2>Your Surprise Is Waiting ✨</h2>
        <p>Enter your details and secret password.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("birthday_login"):

        name = st.text_input("Birthday Person's Name")
        sender = st.text_input("Your Name")
        relation = st.text_input("Relationship")
        memory = st.text_area("One Special Memory")

        password = st.text_input(
            "Secret Password",
            type="password"
        )

        submit = st.form_submit_button(
            "UNLOCK THE EXPERIENCE ✦",
            use_container_width=True
        )

    if submit:

        if password != PASSWORD:
            st.error("Incorrect password! Try again.")

        elif not name.strip():
            st.warning("Please enter the birthday person's name.")

        else:
            st.session_state.name = name
            st.session_state.sender = sender
            st.session_state.relation = relation
            st.session_state.memory = memory
            st.session_state.unlocked = True
            st.session_state.page = 2
            st.rerun()


# ==========================================
# 10. PAGE 2 - BIRTHDAY CELEBRATION
# ==========================================

elif st.session_state.page == 2:

    st.markdown(f"""
    <div class="hero">
        <div class="glow">THE MOMENT HAS ARRIVED</div>
        <h1>HAPPY BIRTHDAY 🎂</h1>
        <h2>{html.escape(st.session_state.name.upper())} ✨</h2>
        <p>Tonight, the stars are shining just for you.</p>
        <h1>🎈 🎉 🎁</h1>
        <p>Your special surprise begins now!</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("DISCOVER YOUR LETTER ➜", use_container_width=True):
        st.session_state.page = 3
        st.rerun()


# ==========================================
# 11. PAGE 3 - AI BIRTHDAY LETTER
# ==========================================

elif st.session_state.page == 3:

    st.markdown("""
    <div class="hero">
        <div class="glow">WORDS FROM THE HEART</div>
        <h1>THE LETTER 💌</h1>
        <p>A special message created just for you.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("GENERATE MY AI LETTER ✨", use_container_width=True):
        generate_letter()

    if st.session_state.letter:
        st.markdown("### Your Personal Birthday Letter")
        st.markdown(st.session_state.letter)

    if st.button("EXPLORE MEMORIES ➜", use_container_width=True):
        st.session_state.page = 4
        st.rerun()


# ==========================================
# 12. PAGE 4 - MEMORIES
# ==========================================

elif st.session_state.page == 4:

    st.markdown(f"""
    <div class="hero">
        <div class="glow">A COLLECTION OF MOMENTS</div>
        <h1>OUR MEMORIES ✨</h1>
        <h2>Some memories stay forever.</h2>
        <p>{html.escape(st.session_state.memory or "Every moment is special.")}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📸 Upload a Special Photo")

    uploaded_photo = st.file_uploader(
        "Choose a birthday picture",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_photo:
        st.image(
            uploaded_photo,
            caption="A beautiful memory ❤️",
            use_container_width=True
        )

    if st.button("OPEN FINAL SURPRISE ➜", use_container_width=True):
        st.session_state.page = 5
        st.rerun()


# ==========================================
# 13. PAGE 5 - FINAL SURPRISE
# ==========================================

elif st.session_state.page == 5:

    st.balloons()

    st.markdown(f"""
    <div class="hero">
        <div class="glow">THE FINAL CHAPTER</div>
        <h1>HAPPY BIRTHDAY 🎂</h1>
        <h2>{html.escape(st.session_state.name.upper())}</h2>
        <h2>MAKE A WISH ✨</h2>
        <p>
        May your future be brighter than the stars,
        your days be full of happiness,
        and your dreams become beautiful realities.
        </p>
        <h1>🎁 🎉 💖</h1>
        <h2>YOUR NEXT CHAPTER STARTS NOW.</h2>
    </div>
    """, unsafe_allow_html=True)

    if st.button("START AGAIN", use_container_width=True):

        for key, value in defaults.items():
            st.session_state[key] = value

        st.rerun()


# ==========================================
# 14. NAVIGATION
# ==========================================

if st.session_state.unlocked and st.session_state.page > 1:

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        if st.button("⬅ PREVIOUS PAGE", use_container_width=True):

            st.session_state.page = max(
                2,
                st.session_state.page - 1
            )

            st.rerun()

    with col2:
        if st.button("RESTART ↺", use_container_width=True):

            for key, value in defaults.items():
                st.session_state[key] = value

            st.rerun()


# ==========================================
# 15. FOOTER
# ==========================================

st.markdown("""
<div style="text-align:center;padding:25px;color:#d5a8ff">
    ✦ Made with creativity and AI ✦
    <br>
    Cinematic Birthday Experience
</div>
""", unsafe_allow_html=True)
