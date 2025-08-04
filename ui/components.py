
import streamlit as st
from typing import List, Dict, Any, Optional
from ui.config_loader import Config

def song_input_form() -> Dict[str, Any]:
    """
    Form for song creation matching the screenshot design.
    """
    with st.form("song_input_form"):
        # Song name
        song_name = st.text_input("Song Name", placeholder="Enter your song name")
        
        # Genres multiselect and custom genre input
        genres = Config.get('lyrics', 'genres', default=[
            "pop", "rock", "hip-hop", "country", "jazz", 
            "electronic", "folk", "r&b", "indie", "classical"
        ])
        selected_genres = st.multiselect("Genres", genres)
        custom_genre = st.text_input("Custom Genre (optional)", placeholder="Enter your own genre")
        all_genres = selected_genres.copy()
        if custom_genre:
            all_genres.append(custom_genre)

        # Lyrics area with generate lyrics submit button
        if 'lyrics_text' not in st.session_state:
            st.session_state.lyrics_text = ""
        col1, col2 = st.columns([4, 1])
        with col1:
            lyrics = st.text_area("Lyrics", value=st.session_state.lyrics_text, height=200, placeholder="Write or generate lyrics...")
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)  # Spacing
            generate_lyrics = st.form_submit_button("generate lyrics")

        # Generate lyrics with Gemini if button pressed
        if generate_lyrics:
            try:
                from core.genLyrics import generate_song_data
                result = generate_song_data(title=song_name, genres=all_genres)
                lyrics_result = result.get("lyrics", "")
                st.session_state.lyrics_text = lyrics_result
                st.rerun()
            except Exception as e:
                st.session_state.lyrics_text = ""
                st.error(f"Failed to generate lyrics: {e}")

        # Main generate button
        submit = st.form_submit_button("generate", type="primary", use_container_width=True)

    return {
        "song_name": song_name,
        "genres": all_genres,
        "lyrics": lyrics,
        "generate_lyrics": generate_lyrics,
        "submitted": submit
    }

def display_lyrics(lyrics: str, title: Optional[str] = None, genres: Optional[str] = None):
    """
    Display generated lyrics in a styled box.
    """
    if title:
        st.subheader(f"🎤 {title}")
    if genres:
        st.caption(f"Genres: {genres}")
    st.code(lyrics, language="markdown")

def display_audio(audio_url: str, label: str = "Generated Audio"):
    """
    Display an audio player for a given audio URL or file path.
    """
    st.audio(audio_url, format="audio/mp3", start_time=0)
    st.caption(label)

def display_cover_image(image_url: str, caption: Optional[str] = None):
    """
    Display a cover image with optional caption.
    """
    st.image(image_url, caption=caption, use_column_width=True)

def display_metadata(metadata: Dict[str, Any]):
    """
    Display song metadata in an expandable section.
    """
    with st.expander("Show Song Metadata"):
        st.json(metadata)

def download_button(data: bytes, filename: str, label: str = "Download"):
    """
    Display a download button for any file.
    """
    st.download_button(label, data, file_name=filename)

def error_message(msg: str):
    """
    Display an error message in Streamlit.
    """
    st.error(msg)

def success_message(msg: str):
    """
    Display a success message in Streamlit.
    """
    st.success(msg)

def loading_spinner(text: str = "Loading..."):
    """
    Context manager for a loading spinner.
    Usage: with loading_spinner("Generating..."): ...
    """
    return st.spinner(text)

def preview_section(title: str, content_type: str = "box"):
    """Create a styled preview section."""
    st.markdown(f"""
    <div style="margin-bottom: 1rem;">
        <h3 style="margin-bottom: 0.5rem;">{title}</h3>
        <div style="background-color: #f0f2f6;
                    border-radius: 0.5rem;
                    min-height: {200 if content_type == "box" else 100}px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    padding: 1rem;">
            <div style="text-align: center;">
                <p style="color: #666;">Preview will appear here</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def display_song_preview(audio_url: Optional[str] = None):
    """Display song preview with player."""
    st.subheader("Song")
    if audio_url:
        st.audio(audio_url, format="audio/mp3")
        progress = st.progress(100, "Generation complete")
    else:
        progress = st.progress(0, "Waiting to generate...")
        preview_section("Audio Preview", "player")

def display_cover_preview(image_url: Optional[str] = None):
    """Display cover image preview."""
    st.subheader("Cover Image")
    if image_url:
        st.image(image_url, use_column_width=True)
    else:
        preview_section("Cover Preview", "box")

def display_video_preview(video_url: Optional[str] = None):
    """Display music video preview."""
    st.subheader("Music Video")
    if video_url:
        st.video(video_url)
    else:
        preview_section("Video Preview", "box")

def action_buttons(has_content: bool = False):
    """Display action buttons."""
    col1, col2 = st.columns(2)
    with col1:
        st.button(
            "download",
            type="primary",
            disabled=not has_content,
            use_container_width=True,
        )
    with col2:
        st.button(
            "post on youtube",
            type="secondary",
            disabled=not has_content,
            use_container_width=True,
        )
