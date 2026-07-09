import streamlit as st
import sys
import os

# Add root to pythonpath
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.main import AcademicAdminSystem
from src.baseline.rule_engine import baseline_engine
from frontend.components import render_sidebar, render_message

st.set_page_config(page_title="Academic MAS Evaluator", layout="wide")

st.title("🎓 Academic Administrative Automation MAS")
st.markdown("A Layered Governance Multi-Agent System Evaluation Framework")

mode, mock_student_id = render_sidebar()

# Initialize session state for chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    render_message(msg["role"], msg["content"])

# Chat Input
if prompt := st.chat_input("Enter a student request (e.g., 'I missed my exam due to illness, how do I apply for an extension?'):"):
    # Prepend student ID for context
    full_prompt = f"[Student ID: {mock_student_id}] {prompt}"
    
    st.session_state.messages.append({"role": "user", "content": full_prompt})
    render_message("user", full_prompt)
    
    with st.spinner(f"Processing via {mode}..."):
        if mode == "Layered MAS (CrewAI)":
            # Lazy load the system to avoid cold start issues
            if "mas_system" not in st.session_state:
                st.session_state.mas_system = AcademicAdminSystem()
            
            result = st.session_state.mas_system.process_request(full_prompt)
        else:
            # Rule-Based Baseline
            result = baseline_engine.process_request(full_prompt)
            
        status = result["status"]
        response_text = result["response"]
        
        # Formatting the response
        reply = f"**Status:** {status}\n\n"
        if result.get("escalated"):
            reply += "🚨 **ESCALATED TO HUMAN REVIEW**\n\n"
            
        reply += f"**Response:**\n{response_text}"
        
        st.session_state.messages.append({"role": "assistant", "content": reply})
        render_message("assistant", reply)
