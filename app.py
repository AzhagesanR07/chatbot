import random
import streamlit as st
from textblob import TextBlob
from datetime import datetime

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="Mental Health Companion",
    page_icon="🧠",
    layout="wide"
)

# ==========================================
# SESSION STATE
# ==========================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "journal_entries" not in st.session_state:
    st.session_state.journal_entries = []

if "mood_history" not in st.session_state:
    st.session_state.mood_history = []

# ==========================================
# SENTIMENT ANALYSIS
# ==========================================

def detect_sentiment(text):
    """
    Detects mood from free text using TextBlob polarity/subjectivity.
    Covers Happy / Sad / Angry / Anxious / Neutral so relaxation tips
    for all five moods can actually be reached (previously Angry and
    Anxious were unreachable from this function).
    """
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity

    lowered = text.lower()

    anxious_markers = [
        "anxious", "anxiety", "nervous", "panic", "worried",
        "overwhelmed", "can't stop thinking", "on edge"
    ]
    angry_markers = [
        "angry", "furious", "mad", "annoyed", "irritated",
        "frustrated", "pissed", "rage"
    ]

    if any(word in lowered for word in anxious_markers):
        return "Anxious 😰"

    if any(word in lowered for word in angry_markers):
        return "Angry 😠"

    if polarity > 0.3:
        return "Happy 😊"
    elif polarity < -0.3:
        return "Sad 😔"
    else:
        return "Neutral 😌"

# ==========================================
# RELAXATION TIPS
# ==========================================

def get_relaxation_tip(mood):
    tips = {
        "Happy 😊":
            "Keep a gratitude journal and celebrate small wins.",

        "Sad 😔":
            "Try deep breathing for 5 minutes and talk to someone you trust.",

        "Neutral 😌":
            "Take a short walk and stay hydrated.",

        "Angry 😠":
            "Pause, breathe deeply, and count slowly from 1 to 10.",

        "Anxious 😰":
            "Try the 4-7-8 breathing technique to calm your mind."
    }

    return tips.get(mood, "Take a short break and practice mindfulness.")

# ==========================================
# CRISIS DETECTION
# ==========================================

# NOTE: A short keyword list is NOT a reliable safety net on its own.
# This list is intentionally broader than the original four words and
# covers common indirect phrasings, but it should not be treated as
# comprehensive. If this app is used by real students, pair this with
# a properly validated crisis-classification approach and a clear
# escalation path to a human (counselor, helpline, mandated reporter
# workflow) rather than relying on string matching alone.
CRISIS_PHRASES = [
    "suicide", "suicidal", "kill myself", "end my life", "end it all",
    "want to die", "wish i was dead", "wish i were dead",
    "don't want to be here anymore", "do not want to be here anymore",
    "can't go on", "cannot go on", "no reason to live",
    "self harm", "self-harm", "hurting myself", "hurt myself",
    "cutting myself", "hopeless", "better off without me",
    "can't take it anymore", "cannot take it anymore",
]

CRISIS_MESSAGE = """
🚨 **It sounds like you might be going through something really difficult right now.**

If you are in immediate danger, please contact local emergency services right away.

If you're having thoughts of suicide or self-harm, please reach out now to a crisis line, a counselor, or a trusted adult — you don't have to handle this alone, and support is available.

This chatbot is not equipped to provide crisis support.
"""

def contains_crisis_language(text):
    lowered = text.lower()
    return any(phrase in lowered for phrase in CRISIS_PHRASES)

# ==========================================
# RULE-BASED WELLNESS RESPONSE (no external API)
# ==========================================

# Templates are organized by mood. Each entry is a (validation,
# coping_strategy, follow_up_question) triple. A response is built by
# picking one combination, so the app works fully offline with no
# API key and no network call.

RESPONSE_TEMPLATES = {
    "Happy 😊": [
        (
            "It's wonderful to hear you're feeling good right now.",
            "Try writing down one specific thing that contributed to this feeling, "
            "so you can look back on it later.",
            "What's the best part of your day been so far?",
        ),
        (
            "I'm glad something is going well for you today.",
            "Consider sharing this good feeling with someone close to you — "
            "positive moments tend to grow when they're shared.",
            "Is there anything you're looking forward to this week?",
        ),
    ],
    "Sad 😔": [
        (
            "It sounds like you're carrying something heavy right now, and that's hard.",
            "Try giving yourself a few quiet minutes — slow breathing or stepping "
            "outside can help even a little.",
            "Is there someone you trust who you could talk to about this?",
        ),
        (
            "I'm sorry you're feeling this way. That sounds really tough.",
            "Sometimes writing down exactly what's bothering you can make it feel "
            "a bit more manageable.",
            "What's one small thing that's usually helped you feel even slightly better?",
        ),
    ],
    "Angry 😠": [
        (
            "It makes sense that you'd feel frustrated about this.",
            "Before responding to whatever triggered this, try counting slowly to "
            "ten and taking a few deep breaths.",
            "What happened that brought up this feeling?",
        ),
        (
            "That sounds genuinely frustrating to deal with.",
            "Stepping away for a few minutes, even just to a different room, can "
            "help the intensity settle before you decide what to do next.",
            "Is this something you can address directly, or does it need some time first?",
        ),
    ],
    "Anxious 😰": [
        (
            "It sounds like your mind is racing a bit right now, and that's exhausting.",
            "Try the 4-7-8 breathing technique: inhale for 4 seconds, hold for 7, "
            "exhale for 8, and repeat a few times.",
            "What's the specific thing that's worrying you most right now?",
        ),
        (
            "Feeling anxious like this can be really draining.",
            "Grounding yourself by naming 5 things you can see and 3 things you can "
            "hear right now can help bring you back to the present moment.",
            "Is this worry about something happening soon, or more general?",
        ),
    ],
    "Neutral 😌": [
        (
            "Thanks for sharing what's on your mind.",
            "A short walk or a glass of water can be a nice reset if things feel flat.",
            "Is there anything specific you'd like to talk through?",
        ),
        (
            "I hear you — sounds like a fairly even kind of day.",
            "This can be a good moment to check in with yourself: any small task "
            "you've been putting off that you have energy for now?",
            "How has your day been overall?",
        ),
    ],
}


def get_wellness_response(user_message, mood):
    """
    Builds an empathetic response locally, without calling any external
    API. Picks a random validation/strategy/question template for the
    detected mood and assembles a short supportive message.
    """
    templates = RESPONSE_TEMPLATES.get(mood, RESPONSE_TEMPLATES["Neutral 😌"])
    validation, strategy, question = random.choice(templates)

    return f"{validation} {strategy}\n\n{question}"


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("📊 Mood Tracker")

selected_mood = st.sidebar.radio(
    "How are you feeling today?",
    [
        "Happy 😊",
        "Sad 😔",
        "Angry 😠",
        "Calm 😌",
        "Confused 🤔",
        "Confident 💪",
        "Anxious 😰"
    ]
)

if st.sidebar.button("Save Mood"):

    st.session_state.mood_history.append({
        "time": datetime.now().strftime("%d-%m-%Y %H:%M"),
        "mood": selected_mood
    })

    st.sidebar.success("Mood saved!")

if st.session_state.mood_history:

    st.sidebar.markdown("### Recent Mood History")

    for item in st.session_state.mood_history[-5:]:
        st.sidebar.write(
            f"{item['time']} → {item['mood']}"
        )

# ==========================================
# MAIN TITLE
# ==========================================

st.title("🧠 Mental Health Companion Chatbot")
st.write(
    "A safe AI-powered wellness assistant for students."
)

# ==========================================
# TABS
# ==========================================

tab1, tab2, tab3 = st.tabs(
    ["💬 Chatbot", "📓 Journal", "📈 Wellness Dashboard"]
)

# ==========================================
# TAB 1 : CHATBOT
# ==========================================

with tab1:

    st.subheader("Talk with your Wellness Companion")

    user_input = st.text_area(
        "Share what's on your mind:"
    )

    if st.button("Send"):

        if user_input:

            # Check for crisis language FIRST, before generating
            # an AI response, so the warning is never delayed or
            # buried under chatbot output.
            is_crisis = contains_crisis_language(user_input)

            if is_crisis:
                st.error(CRISIS_MESSAGE)

            detected_mood = detect_sentiment(user_input)

            response = get_wellness_response(
                user_input,
                detected_mood
            )

            relaxation_tip = get_relaxation_tip(
                detected_mood
            )

            st.session_state.chat_history.append(
                {
                    "user": user_input,
                    "bot": response,
                    "mood": detected_mood
                }
            )

            st.success(f"Detected Mood: {detected_mood}")

            st.info(f"💡 Relaxation Tip: {relaxation_tip}")

            st.markdown("### 🤖 AI Response")
            st.write(response)

        else:
            st.warning("Please share something before sending.")

# ==========================================
# CHAT HISTORY
# ==========================================

    if st.session_state.chat_history:

        st.markdown("---")
        st.subheader("Chat History")

        for chat in reversed(
            st.session_state.chat_history[-10:]
        ):
            st.write(f"👤 You: {chat['user']}")
            st.write(f"🤖 Bot: {chat['bot']}")
            st.write(f"😊 Mood: {chat['mood']}")
            st.write("---")

# ==========================================
# TAB 2 : JOURNAL
# ==========================================

with tab2:

    st.subheader("Personal Journal")

    journal_text = st.text_area(
        "Write your thoughts..."
    )

    if st.button("Save Journal Entry"):

        if journal_text:

            mood = detect_sentiment(
                journal_text
            )

            if contains_crisis_language(journal_text):
                st.error(CRISIS_MESSAGE)

            st.session_state.journal_entries.append(
                {
                    "time": datetime.now().strftime(
                        "%d-%m-%Y %H:%M"
                    ),
                    "entry": journal_text,
                    "mood": mood
                }
            )

            st.success(
                "Journal entry saved successfully!"
            )
        else:
            st.warning("Please write something before saving.")

    if st.session_state.journal_entries:

        st.markdown("### Previous Entries")

        for entry in reversed(
            st.session_state.journal_entries
        ):
            st.write(
                f"📅 {entry['time']} | Mood: {entry['mood']}"
            )
            st.write(entry["entry"])
            st.write("---")

# ==========================================
# TAB 3 : DASHBOARD
# ==========================================

with tab3:

    st.subheader("Wellness Dashboard")

    st.metric(
        "Total Journal Entries",
        len(st.session_state.journal_entries)
    )

    st.metric(
        "Total Conversations",
        len(st.session_state.chat_history)
    )

    st.metric(
        "Mood Records",
        len(st.session_state.mood_history)
    )

    if st.session_state.mood_history:

        st.markdown("### Recent Moods")

        moods = [
            item["mood"]
            for item in st.session_state.mood_history
        ]

        st.write(moods)

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")
st.caption(
    "⚠️ This chatbot is for emotional support only and is not a substitute "
    "for professional mental health care. Responses are generated locally "
    "from pre-written templates (no external AI service is used). "
    "If you are in crisis, please contact local emergency services or a "
    "crisis helpline."
)