import streamlit as st
from huggingface_hub import InferenceClient

st.set_page_config(page_title="AI Study Sparring Partner", page_icon="🧠")
st.title("🧠 AI Study Sparring Partner")
st.write("Pick a mode, enter a topic, and test what you actually know!")

api_key = st.sidebar.text_input("Enter your Hugging Face Token:", type="password")

mode = st.sidebar.selectbox(
    "Choose Study Mode:",
    ["Spot the Bluff (Find 3 Mistakes)", "Teach the Bot (Feynman Mode)", "Strict Viva Examiner"]
)

prompts = {
    "Spot the Bluff (Find 3 Mistakes)": (
        "You are a tricky tutor. When the user gives a topic, write a 1-paragraph summary "
        "that includes 3 subtle factual errors. Ask the student to find all 3 mistakes. "
        "Do not reveal the answers until they guess."
    ),
    "Teach the Bot (Feynman Mode)": (
        "You are a curious 10-year-old student. Ask the user to explain their chosen topic. "
        "Keep asking simple 'why' and 'how' questions until they explain it without jargon."
    ),
    "Strict Viva Examiner": (
        "You are a strict Indian school/college viva examiner. Ask one tough conceptual question "
        "at a time on the user's topic, grade their answer out of 10, and ask a follow-up."
    )
}

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("Reset Chat"):
    st.session_state.messages = []
    st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if user_input := st.chat_input("Enter a topic (e.g., Photosynthesis, Newton's 3rd Law)..."):
    if not api_key:
        st.warning("Please tap the '>>' arrow at the top-left and enter your Hugging Face token first!")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    client = InferenceClient(api_key=api_key.strip())
    chat_messages = [{"role": "system", "content": prompts[mode]}] + st.session_state.messages

    response = client.chat.completions.create(
        model="Qwen/Qwen2.5-72B-Instruct",
        messages=chat_messages,
        max_tokens=500,
        temperature=0.7
    )

    ai_reply = response.choices[0].message.content
    st.session_state.messages.append({"role": "assistant", "content": ai_reply})
    with st.chat_message("assistant"):
        st.markdown(ai_reply)

