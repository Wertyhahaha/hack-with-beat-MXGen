
import streamlit as st
from ui import components

def welcome_screen():
    """Display the welcome screen with a start button."""
    st.markdown("""
    <style>
        .welcome-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 70vh;
            text-align: center;
        }
        .welcome-title {
            font-size: 2.8rem;
            font-weight: bold;
            margin-bottom: 1.2rem;
            color: #FFFFFF;
        }
        .welcome-subtitle {
            font-size: 1.25rem;
            color: #bbb;
            margin-bottom: 2.5rem;
        }
        .stButton>button {
            background: linear-gradient(90deg, #ff6a00 0%, #ee0979 100%);
            color: #fff;
            font-size: 1.2rem;
            font-weight: bold;
            border-radius: 8px;
            padding: 0.75rem 2.5rem;
            margin-top: 0.5rem;
            box-shadow: 0 4px 16px rgba(238,9,121,0.08);
        }
    </style>
    <div class="welcome-container">
        <div class="welcome-title">Welcome to MXGen</div>
        <div class="welcome-subtitle">Streamline your music production process</div>
        <div style="margin-top: 1.5rem;">
            <!-- Streamlit button will be rendered here -->
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("🚀 Start", key="start_btn",   use_container_width=True):
            st.session_state.started = True
            st.rerun()

def main_app():
    """Display the main application form and output preview."""
    import os
    import json
    from core.genLyrics import generate_song_data
    from core.genAudio import generate_song, download_music
    from core.genMusicVid import RotorVideoGenerator, download_video
    from ui.config_loader import Config

    st.title("Lyrics Generator")
    col1, col2 = st.columns([2, 1])
    # State for generated content
    if 'lyrics_data' not in st.session_state:
        st.session_state.lyrics_data = None
    if 'audio_file' not in st.session_state:
        st.session_state.audio_file = None
    if 'audio_result' not in st.session_state:
        st.session_state.audio_result = None

    with col1:
        with st.container():
            st.markdown('<div class="form-container">', unsafe_allow_html=True)
            form_result = components.song_input_form()
            if form_result["submitted"]:
                if form_result["theme"] and form_result["genre"] and form_result["duration"]:
                    with components.loading_spinner("Generating..."):
                        # 1. Generate lyrics and metadata
                        lyrics_data = generate_song_data(form_result["theme"])
                        st.session_state.lyrics_data = lyrics_data
                        # 2 & 3. Music generation is disabled; always use placeholder audio
                        st.session_state.audio_result = None
                        st.session_state.audio_file = None

                        # 4. Video generation is disabled; always use placeholder video
                        st.session_state.video_file = None
                    components.success_message("Generated successfully!")
                    st.balloons()
                else:
                    components.error_message("Please fill in all fields")
            st.markdown('</div>', unsafe_allow_html=True)
            # --- Lyrics display logic ---
            # Always show the latest generated lyrics if available, else fallback to placeholder
            never_gonna_lyrics = '''[Verse 1]
We're no strangers to love
You know the rules and so do I
A full commitment's what I'm thinking of
You wouldn't get this from any other guy

[Pre-Chorus]
I just wanna tell you how I'm feeling
Gotta make you understand

[Chorus]
Never gonna give you up
Never gonna let you down
Never gonna run around and desert you
Never gonna make you cry
Never gonna say goodbye
Never gonna tell a lie and hurt you

[Verse 2]
We've known each other for so long
Your heart's been aching, but you're too shy to say it
Inside, we both know what's been going on
We know the game and we're gonna play it

[Pre-Chorus]
And if you ask me how I'm feeling
Don't tell me you're too blind to see

[Chorus]
Never gonna give you up
Never gonna let you down
Never gonna run around and desert you
Never gonna make you cry
Never gonna say goodbye
Never gonna tell a lie and hurt you

[Bridge]
(Ooh, give you up)
(Ooh, give you up)
Never gonna give, never gonna give
(Give you up)
Never gonna give, never gonna give
(Give you up)

[Verse 3]
We've known each other for so long
Your heart's been aching, but you're too shy to say it
Inside, we both know what's been going on
We know the game and we're gonna play it

[Pre-Chorus]
I just wanna tell you how I'm feeling
Gotta make you understand

[Chorus]
Never gonna give you up
Never gonna let you down
Never gonna run around and desert you
Never gonna make you cry
Never gonna say goodbye
Never gonna tell a lie and hurt you'''

            lyrics_data = st.session_state.get("lyrics_data")
            if lyrics_data and isinstance(lyrics_data, dict) and lyrics_data.get("lyrics") and "Error" not in lyrics_data.get("lyrics"):
                # Use the generated lyrics info from JSON
                lyrics = lyrics_data.get("lyrics", "")
                title = lyrics_data.get("title", "")
                genres = lyrics_data.get("genres", [])
                genre_str = ", ".join(genres) if isinstance(genres, list) else str(genres)
                components.display_lyrics(lyrics, title, genre_str)
            else:
                components.display_lyrics(never_gonna_lyrics, "Never Gonna Give You Up", "pop")
    with col2:
        st.subheader("Output Preview")
        # --- Placeholders ---
        placeholder_audio = "place_holder/jocofullinterview41.mp3"
        placeholder_image = "place_holder/download.jpeg"
        placeholder_video = "place_holder/Rick_Astley_Never_Gonna_Give_You_Up.mp4"

        # Audio output
        audio_file = st.session_state.audio_file if st.session_state.get("audio_file") else placeholder_audio
        components.display_audio(audio_file)
        if st.session_state.get("audio_file"):
            with open(st.session_state.audio_file, "rb") as f:
                components.download_button(f.read(), "audio.mp3", "Download Audio")
        # Image output (always show placeholder for now)
        components.display_cover_image(placeholder_image, caption="Cover Art")
        # Video output
        video_file = st.session_state.get("video_file") if st.session_state.get("video_file") else placeholder_video
        st.video(video_file)

        # Action buttons (disabled for now) at the bottom
        st.markdown("<div style='height:2rem;'></div>", unsafe_allow_html=True)
        col_action1, col_action2 = st.columns(2)
        with col_action1:
            st.button("Download", key="download_btn", use_container_width=True, disabled=True)
        with col_action2:
            st.button("Share on social", key="share_btn", use_container_width=True, disabled=True)

