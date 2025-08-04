
import json
import google.generativeai as genai
from typing import Dict, Any
import os
from dotenv import load_dotenv
import logging

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=api_key)

model = genai.GenerativeModel(
    'gemini-2.5-flash',
    generation_config={"response_mime_type": "application/json"}
)

def generate_song_data(prompt: str = None, title: str = None, genres = None) -> Dict[str, Any]:
    """
    Generate complete song data as a dictionary from a single prompt or from title and genres using Gemini AI.
    Args:
        prompt (str): Song description prompt (optional)
        title (str): Song title (optional)
        genres (list or str): Genres (optional)
    Returns:
        Dict[str, Any]: Dictionary with title, lyrics, and genres.
    """
    try:
        if title and genres:
            # Generate lyrics only, using title and genres
            if isinstance(genres, list):
                genres_str = ', '.join(genres)
            else:
                genres_str = str(genres)
            lyrics_prompt = f"""
            Write complete, original song lyrics for a song with the following details:
            Title: {title}
            Genres: {genres_str}
            Structure the lyrics with sections like [Verse 1], [Chorus], [Bridge] if appropriate.
            """
            logging.info(f"Gemini lyrics prompt:\n{lyrics_prompt}")
            response = model.generate_content(lyrics_prompt)
            lyrics = response.text.strip() if hasattr(response, 'text') else str(response)
            return {"title": title, "lyrics": lyrics, "genres": genres}
        elif prompt:
            # Generate title, lyrics, and genres from prompt
            comprehensive_prompt = f"""
            Based on this song description: "{prompt}"
            Generate a complete song with the following requirements:
            1. Extract 1-5 most appropriate music genres from the description.
            2. Create a catchy song title that fits the description.
            3. Write complete, original song lyrics with proper structure (e.g., [Verse 1], [Chorus], [Bridge]).
            Return a JSON object with three keys: "title" (string), "lyrics" (string), and "genres" (list).
            """
            logging.info(f"Gemini prompt:\n{comprehensive_prompt}")
            response = model.generate_content(comprehensive_prompt)
            return json.loads(response.text)
        else:
            raise ValueError("Either prompt or (title and genres) must be provided.")
    except json.JSONDecodeError as e:
        logging.error(f"Failed to decode JSON from Gemini response: {e}\nRaw response: {getattr(response, 'text', 'No text in response')}")
        return {"title": "Error", "lyrics": "Failed to generate valid song data.", "genres": "unknown"}
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        return {"title": "Error", "lyrics": f"Error generating song: {str(e)}", "genres": "unknown"}

