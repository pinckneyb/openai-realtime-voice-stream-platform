import pathlib
import streamlit as st


st.set_page_config(page_title="OpenAI Realtime Conversation", layout="centered")
st.title("OpenAI Realtime Conversation (WebRTC)")
st.caption("WebRTC voice assistant using OpenAI Realtime. Start, speak, and interact.")

html_path = pathlib.Path("components/webrtc.html")
if not html_path.exists():
	st.error("Missing components/webrtc.html. Please ensure the component file exists.")
else:
	with html_path.open("r", encoding="utf-8") as f:
		html = f.read()
	st.components.v1.html(html, height=780, scrolling=True)


