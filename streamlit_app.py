import streamlit as st
import time
from app.core.orchestrator import AgentOrchestrator
from app.utils.logger import setup_logger
# Page Config
st.set_page_config(
    page_title="Smart Research Assistant",
    page_icon="🤖",
    layout="wide"
)
st.title("🤖 Smart Research Assistant")
# Initialize Session State for Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []
# Initialize Agent (Cached to prevent reloading on every interactio)
@st.cache_resource
def get_agent():
    return AgentOrchestrator()
try:
    agent = get_agent()
except Exception as e:
    st.error(f"Failed to initialize agent: {e}")
    st.stop()
# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
# Handle User Input
if prompt := st.chat_input("What would you like to research?"):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    # Generate Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        with st.spinner("Researching..."):
            try:
                # Run the orchestrator
                response = agent.run(prompt)
                message_placeholder.markdown(response)
                
                # Add assistant response to history
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"An error occurred: {e}")
                