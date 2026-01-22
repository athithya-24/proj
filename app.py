import streamlit as st
from models.llm import get_chatgroq_model
from db.database import init_db
from rag_pipeline import process_uploaded_pdf, query_rag
from booking_flow import handle_booking_conversation
import admin_dashboard

# Initialize DB on load
init_db()

st.set_page_config(page_title="AI Booking Assistant", layout="wide")

def main():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "booking_data" not in st.session_state:
        st.session_state.booking_data = {}
    
    # Sidebar Navigation
    page = st.sidebar.radio("Navigation", ["Chat", "Admin Dashboard"])
    
    # --- CHAT PAGE ---
    if page == "Chat":
        st.title("🤖 AI Booking Assistant")
        
        # PDF Upload
        with st.sidebar:
            st.header("📂 Knowledge Base")
            uploaded_file = st.file_uploader("Upload PDF", type="pdf")
            if uploaded_file and "vector_store" not in st.session_state:
                with st.spinner("Processing PDF..."):
                    st.session_state.vector_store = process_uploaded_pdf(uploaded_file)
                st.success("PDF Loaded!")

        # Chat Interface
        for msg in st.session_state.messages:
            st.chat_message(msg["role"]).write(msg["content"])

        if prompt := st.chat_input("Type your message..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.chat_message("user").write(prompt)

            llm = get_chatgroq_model()
            
            # Simple Intent Detection Router
            if "book" in prompt.lower() or st.session_state.get("booking_data"):
                response = handle_booking_conversation(llm, prompt, st.session_state)
            else:
                # Use RAG if PDF exists, else General Chat
                if "vector_store" in st.session_state:
                    response = query_rag(st.session_state.vector_store, prompt, llm)
                else:
                    response = llm.invoke(prompt).content

            st.session_state.messages.append({"role": "assistant", "content": response})
            st.chat_message("assistant").write(response)

    # --- ADMIN PAGE ---
    elif page == "Admin Dashboard":
        admin_dashboard.show()

if __name__ == "__main__":
    main()