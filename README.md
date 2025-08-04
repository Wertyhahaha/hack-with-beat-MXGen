# MXGen: AI-Powered Song Generator

MXGen is a modular, config-driven Streamlit application that streamlines the music production process by generating song lyrics using advanced AI models. The project is designed for extensibility, with planned support for music and video generation.

---

## Features

- **AI Lyrics Generation**: Generate creative song lyrics based on your theme and genre using Google Gemini (Generative AI).
- **Configurable UI**: Modular Streamlit interface with TOML-based configuration for easy customization.
- **Multi-Genre & Custom Genre Support**: Select from multiple genres or input your own.
- **Output Preview**: Instantly preview generated lyrics, with placeholders for audio and video.
- **Modern, User-Friendly UI**: Clean, centered design with action buttons and output sections.
- **YouTube Sharing (Upcoming)**: Planned feature to automatically share generated content to YouTube.

> **Note:** Music and video generation features are under construction. Only lyrics (song) generation is currently functional.

---

## Getting Started

### Prerequisites
- Python 3.8+
- [pip](https://pip.pypa.io/en/stable/)

### Installation
1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/mxgen.git
   cd mxgen
   ```
2. **Create and activate a virtual environment:**
   ```bash
   python -m venv hwb
   # On Windows:
   hwb\Scripts\activate
   # On macOS/Linux:
   source hwb/bin/activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Set up environment variables:**
   - Copy `.env.example` to `.env` and add your API keys (see below).

### Environment Variables
Create a `.env` file in the project root with the following keys:
```
GEMINI_API_KEY=your_gemini_api_key
SUNO_API_KEY=your_suno_api_key  # (for future music generation)
YOUTUBE_API_KEY=your_youtube_api_key  # (optional)
ROTOR_CLIENT_ID=your_rotor_client_id  # (for future video generation)
ROTOR_CLIENT_SECRET=your_rotor_client_secret
```

---

## Usage
1. **Start the Streamlit app:**
   ```bash
   streamlit run app.py
   ```
2. **Navigate to the app in your browser** (usually at [http://localhost:8501](http://localhost:8501)).
3. **Generate lyrics:**
   - Enter a theme, select or enter a genre, and set the duration.
   - Click **Generate** to receive AI-generated lyrics.
   - Preview the lyrics and placeholders for audio/video.

---

## Project Structure
```
app.py                  # Main Streamlit entry point
requirements.txt        # Python dependencies
README.md               # Project documentation
.env                    # Environment variables (not committed)
config/settings.py      # App configuration
core/
    genLyrics.py        # Lyrics (song) generation logic
    genAudio.py         # (Planned) Music/audio generation logic
    genMusicVid.py      # (Planned) Video generation logic
    splitMusic.py       # (Utility) Music splitting
    download.py         # (Utility) Download helpers
outputs/                # Output files (audio/video)
spleeter/               # (Optional) Music separation
streamlit/config.toml   # Streamlit config
ui/
    components.py       # UI components (forms, display)
    layout.py           # Main app layout and logic
place_holder/           # Placeholder files for audio, image, video
```

---

## Screenshots

Below are some screenshots of the MXGen app in action:

<p align="center">
  <img src="public/screenshot1.png" alt="MXGen Home" width="600"/>
</p>
<p align="center">
  <img src="public/screenshot2.png" alt="MXGen Lyrics Generation" width="600"/>
</p>

<!-- Add or rename screenshot files as needed in the public/ directory -->

---

## Roadmap
- [x] Lyrics (song) generation with Gemini
- [ ] Music/audio generation (Suno AI integration)
- [ ] Video generation (RotorVideos integration)
- [ ] Download/share functionality
- [ ] Automatic YouTube sharing
- [ ] Improved error handling and user feedback

---

## Contributing
Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

## License
[MIT](LICENSE)

---

## Acknowledgements
- [Streamlit](https://streamlit.io/)
- [Google Gemini](https://ai.google.dev/)
- [Suno AI](https://suno.ai/) (planned)
- [RotorVideos](https://rotorvideos.com/) (planned)
