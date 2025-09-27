import streamlit as st
import ollama

# App title and header
st.set_page_config(page_title="🩺 My Health Buddy", page_icon="🩺")
st.title("🩺 My Health Buddy — Your Personal Assistant")

# Sidebar with disclaimer
st.sidebar.title("⚠️ Important Notice")
st.sidebar.warning("""
This assistant provides general wellness and health information only.

🟥 **NOT A DOCTOR** — Never rely on this for diagnosis or treatment.

🟥 Always consult a licensed healthcare provider for personal medical advice.

🟥 In emergencies, call your local emergency number immediately.
""")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display existing chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle user input
if prompt := st.chat_input("Ask me anything about health, symptoms, diet, fitness..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Prepare system prompt for safety
    system_prompt = """
    You are 'Health Buddy', a cautious, friendly AI health assistant.
    - Provide only general wellness, prevention, or educational info.
    - NEVER diagnose, prescribe, or interpret symptoms as medical conditions.
    - If asked about emergencies, drugs, or diagnosis — redirect to a doctor.
    - Always remind users this is not professional medical advice.
    - If unsure, say: "I recommend consulting a healthcare provider for this."
    """

    # Build message list including system prompt
    messages = [{"role": "system", "content": system_prompt}]
    for msg in st.session_state.messages:
        messages.append({"role": msg["role"], "content": msg["content"]})

    # Show "typing..." effect
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        # Stream response from Ollama
        try:
            stream = ollama.chat(
                model='llama2:7b',
                messages=messages,
                stream=True,
            )

            for chunk in stream:
                full_response += chunk['message']['content']
                message_placeholder.markdown(full_response + "▌")

            message_placeholder.markdown(full_response)

        except Exception as e:
            full_response = "⚠️ Sorry, I encountered an error. Make sure Ollama is running and the model is pulled."
            message_placeholder.error(full_response)
            st.exception(e)

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": full_response})