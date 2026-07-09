import streamlit as st

def render_sidebar():
    st.sidebar.title("MAS Configuration")
    mode = st.sidebar.radio("Processing Engine", ["Layered MAS (CrewAI)", "Rule-Based Baseline"])
    
    st.sidebar.header("Student Information")
    student_id = st.sidebar.text_input("Simulate Student ID", value="STU001")
    
    return mode, student_id

def render_message(role, content):
    with st.chat_message(role):
        st.markdown(content)
