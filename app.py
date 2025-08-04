import streamlit as st
from ui import components
from ui import layout
from ui.config_loader import Config

# Configure page from config
st.set_page_config(
    page_title=Config.get('app', 'page_title', default="🎵 Music Generation Platform"),
    page_icon=Config.get('app', 'page_icon', default="🎵"),
    layout=Config.get('app', 'layout', default="wide"),
    initial_sidebar_state=Config.get('app', 'initial_sidebar_state', default="expanded")
)

# Initialize session state
if 'started' not in st.session_state:
    st.session_state.started = False

# Set Streamlit theme
st.markdown("""
<style>
    .stButton>button {
        border-radius: 4px;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stTextArea>div>div>textarea {
        font-family: monospace;
    }
</style>
""", unsafe_allow_html=True)

def main():
    if not st.session_state.started:
        layout.welcome_screen()
    else:
        if st.button("← Back to Welcome", key="back_btn"):
            st.session_state.started = False
            st.rerun()
        layout.main_app()

if __name__ == "__main__":
    main()