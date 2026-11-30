"""Interfaz del chat con Streamlit."""

import streamlit as st

import chat_logic

st.set_page_config(page_title="Asistente", page_icon="💬")
st.title("💬 Asistente virtual - Cloud Practitioner")
st.caption("Bienvenido. Escriba su consulta y con gusto le ayudaremos.")

if "history" not in st.session_state:
    st.session_state.history = []

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if question := st.chat_input("Escriba su mensaje aquí..."):
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Pensando..."):
                answer = chat_logic.ask(st.session_state.history, question)
            st.markdown(answer)
        except Exception:
            st.error("Lo sentimos, no fue posible obtener una respuesta. Intente nuevamente.")
