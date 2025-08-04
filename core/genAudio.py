
import requests
import json
import time
import os
import logging
from typing import Optional, Dict, Any
from dotenv import load_dotenv



def generate_song(
    mode: str = "autopilot",
    lyrics_data: Optional[dict] = None,
    custom_prompt: Optional[str] = None,
    style: Optional[str] = None,
    duration: int = 30,
    model: str = "chirp-v3"
) -> Dict[str, Any]:
    """
    Generate a song using SunoAIClient.
    
    Args:
        mode (str): 'autopilot' (AI builds prompt from lyrics_data) or 'custom' (user provides prompt and params)
        lyrics_data (dict): dict with keys 'title', 'lyrics', 'genres' (required for autopilot)
        custom_prompt (str): prompt for custom mode (required for custom mode)
        style (str): genre/style for Suno
        duration (int): song duration in seconds
        model (str): Suno model/version (default: best available)
    Returns:
        Dict[str, Any]: Suno API response
    """
    if not suno_client:
        return {"error": "SunoAIClient not initialized.", "success": False}

    if mode == "autopilot":
        if not lyrics_data:
            return {"error": "lyrics_data required for autopilot mode.", "success": False}
        title = lyrics_data.get("title", "Untitled Song")
        lyrics = lyrics_data.get("lyrics", "")
        genres = lyrics_data.get("genres", "")
        if not lyrics.strip():
            logging.error("No lyrics provided in lyrics_data.")
            return {"error": "No lyrics provided.", "success": False}
        prompt_parts = []
        if title:
            prompt_parts.append(f"Song Title: {title}")
        if genres:
            prompt_parts.append(f"Genres: {genres}")
        prompt_parts.append("Lyrics:")
        prompt_parts.append(lyrics)
        suno_prompt = "\n".join(prompt_parts)
        logging.info(f"[Autopilot] Composed Suno prompt from lyrics_data:\n{suno_prompt}")
        style_to_use = style
        if not style_to_use and genres:
            if isinstance(genres, str):
                style_to_use = genres.split("|")[0].strip()
            elif isinstance(genres, list) and genres:
                style_to_use = genres[0]
        return suno_client.generate_music(suno_prompt, style=style_to_use, duration=duration, model=model, instrumental=False)

    elif mode == "custom":
        if not custom_prompt:
            return {"error": "custom_prompt required for custom mode.", "success": False}
        logging.info(f"[Custom] Using user-provided prompt for Suno:\n{custom_prompt}")
        return suno_client.generate_music(custom_prompt, style=style, duration=duration, model=model, instrumental=False)

    else:
        return {"error": f"Unknown mode: {mode}", "success": False}


# Configure logging
logging.basicConfig(level=logging.INFO)

# Load environment variables from .env file
load_dotenv()

class SunoAIClient:
    """
    A client for interacting with the Suno AI API to generate music.
    Designed to be used as a module in larger applications.
    """
    
    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.suno.ai/v1", session: Optional[requests.Session] = None):
        """
        Initialize the Suno AI client.
        
        Args:
            api_key: Your Suno AI API key (if None, will try to load from .env file)
            base_url: Base URL for the Suno AI API
            session: An optional requests.Session object to use for HTTP requests.
        """
        self.api_key = api_key or os.getenv("SUNO_API_KEY")
        if not self.api_key:
            logging.error("API key is required. Set SUNO_API_KEY in .env file or pass api_key parameter.")
            raise ValueError("API key is required. Set SUNO_API_KEY in .env file or pass api_key parameter.")

        self.base_url = base_url
        
        # Use a requests.Session for connection pooling and efficiency
        self.session = session or requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
    
    def generate_music(self, 
                      prompt: str, 
                      style: Optional[str] = None,
                      duration: Optional[int] = 30,
                      model: Optional[str] = "chirp-v3",
                      instrumental: bool = False,
                      wait_for_completion: bool = True,
                      timeout: int = 300) -> Dict[str, Any]:
        """
        Generate music using Suno AI.
        
        Args:
            prompt: Text description of the music to generate
            style: Musical style/genre (optional)
            duration: Duration in seconds
            instrumental: Whether to generate instrumental music
            wait_for_completion: Whether to wait for generation to complete
            timeout: Maximum time to wait for completion in seconds
            
        Returns:
            Dictionary containing generation results or error information
        """
        payload = {
            "prompt": prompt,
            "duration": duration,
            "instrumental": instrumental,
            "model": model
        }

        if style:
            payload["style"] = style

        logging.info(f"Requesting music generation: prompt='{prompt}', style='{style}', duration={duration}, model='{model}', instrumental={instrumental}")
        try:
            response = self.session.post(
                f"{self.base_url}/generate",
                json=payload,
                timeout=30
            )

            response.raise_for_status()
            result = response.json()
            logging.info(f"Music generation request successful. Response: {result}")

            if wait_for_completion and "id" in result:
                logging.info(f"Waiting for completion of generation id: {result['id']}")
                return self._wait_for_completion(result["id"], timeout)

            return {**result, "success": True}

        except requests.exceptions.RequestException as e:
            logging.error(f"API request failed: {str(e)}")
            return {"error": f"API request failed: {str(e)}", "success": False}
        except json.JSONDecodeError as e:
            logging.error(f"Failed to parse API response: {str(e)}")
            return {"error": f"Failed to parse API response: {str(e)}", "success": False}
    
    def get_generation_status(self, generation_id: str) -> Dict[str, Any]:
        """
        Get the status of a music generation task.
        
        Args:
            generation_id: ID of the generation task
            
        Returns:
            Dictionary containing status information
        """
        try:
            logging.info(f"Checking status for generation id: {generation_id}")
            response = self.session.get(
                f"{self.base_url}/generate/{generation_id}",
                timeout=10
            )

            response.raise_for_status()
            status = response.json()
            logging.info(f"Status for generation id {generation_id}: {status}")
            return status

        except requests.exceptions.RequestException as e:
            logging.error(f"Status check failed: {str(e)}")
            return {"error": f"Status check failed: {str(e)}", "success": False}
    
    def _wait_for_completion(self, generation_id: str, max_wait: int = 300) -> Dict[str, Any]:
        """
        Wait for music generation to complete.
        
        Args:
            generation_id: ID of the generation task
            max_wait: Maximum time to wait in seconds
            
        Returns:
            Final generation result
        """
        start_time = time.time()
        while time.time() - start_time < max_wait:
            status_data = self.get_generation_status(generation_id)

            if "error" in status_data:
                logging.error(f"Error while waiting for completion: {status_data['error']}")
                return status_data

            status = status_data.get("status")
            if status == "completed":
                logging.info(f"Generation {generation_id} completed.")
                return {**status_data, "success": True}
            elif status == "failed":
                logging.error(f"Generation {generation_id} failed.")
                return {"error": "Music generation failed", "success": False}

            time.sleep(5)

        logging.error(f"Generation {generation_id} timed out after {max_wait} seconds.")
        return {"error": "Generation timed out", "success": False}
    
    def download_audio(self, audio_url: str, filename: str) -> Dict[str, Any]:
        """
        Download generated audio file.
        
        Args:
            audio_url: URL of the generated audio
            filename: Local filename to save the audio
            
        Returns:
            Dictionary with success status and any error information
        """
        try:
            logging.info(f"Downloading audio from {audio_url} to {filename}")
            response = requests.get(audio_url, stream=True, timeout=60)
            response.raise_for_status()

            dir_name = os.path.dirname(filename)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)

            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            logging.info(f"Audio downloaded successfully: {filename}")
            return {
                "success": True,
                "filename": filename,
                "message": f"Audio downloaded successfully: {filename}"
            }

        except requests.exceptions.RequestException as e:
            logging.error(f"Download failed: {str(e)}")
            return {"error": f"Download failed: {str(e)}", "success": False}
        except IOError as e:
            logging.error(f"File write failed: {str(e)}")
            return {"error": f"File write failed: {str(e)}", "success": False}
    
    def get_user_credits(self) -> Dict[str, Any]:
        """
        Get user's remaining credits.
        
        Returns:
            Dictionary with credit information
        """
        try:
            logging.info("Checking user credits.")
            response = self.session.get(
                f"{self.base_url}/user/credits",
                timeout=10
            )

            response.raise_for_status()
            result = response.json()
            logging.info(f"User credits: {result}")
            return {**result, "success": True}

        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to get credits: {str(e)}")
            return {"error": f"Failed to get credits: {str(e)}", "success": False}
    
    def list_generations(self, limit: int = 10) -> Dict[str, Any]:
        """
        List recent music generations.
        
        Args:
            limit: Maximum number of generations to return
            
        Returns:
            Dictionary containing list of generations
        """
        try:
            logging.info(f"Listing last {limit} generations.")
            response = self.session.get(
                f"{self.base_url}/generations",
                params={"limit": limit},
                timeout=10
            )

            response.raise_for_status()
            result = response.json()
            logging.info(f"Generations list: {result}")
            return {**result, "success": True}

        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to list generations: {str(e)}")
            return {"error": f"Failed to list generations: {str(e)}", "success": False}
    
    def delete_generation(self, generation_id: str) -> Dict[str, Any]:
        """
        Delete a music generation.
        
        Args:
            generation_id: ID of the generation to delete
            
        Returns:
            Dictionary with success status
        """
        try:
            logging.info(f"Deleting generation id: {generation_id}")
            response = self.session.delete(
                f"{self.base_url}/generate/{generation_id}",
                timeout=10
            )

            response.raise_for_status()
            logging.info(f"Generation {generation_id} deleted successfully.")
            return {"success": True, "message": "Generation deleted successfully"}

        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to delete generation: {str(e)}")
            return {"error": f"Failed to delete generation: {str(e)}", "success": False}


# --- Convenience Functions ---
# Create a single, module-level client instance for efficiency.
# This avoids re-creating the client and its session on every function call.
try:
    suno_client = SunoAIClient()
except ValueError:
    suno_client = None
    logging.warning("SunoAIClient could not be initialized. SUNO_API_KEY might be missing.")

# Convenience functions for common use cases

def generate_instrumental(prompt: str, style: Optional[str] = None, duration: int = 30) -> Dict[str, Any]:
    """
    Quick function to generate instrumental music.
    """
    if not suno_client:
        return {"error": "SunoAIClient not initialized.", "success": False}
    logging.info(f"Convenience: generate_instrumental called with prompt='{prompt}', style='{style}', duration={duration}")
    return suno_client.generate_music(prompt, style=style, duration=duration, instrumental=True)

def check_credits() -> Dict[str, Any]:
    """
    Quick function to check remaining credits.
    """
    if not suno_client:
        return {"error": "SunoAIClient not initialized.", "success": False}
    logging.info("Convenience: check_credits called.")
    return suno_client.get_user_credits()

def download_music(audio_url: str, filename: str) -> Dict[str, Any]:
    """
    Quick function to download music from URL.
    """
    if not suno_client:
        return {"error": "SunoAIClient not initialized.", "success": False}
    logging.info(f"Convenience: download_music called with audio_url='{audio_url}', filename='{filename}'")
    return suno_client.download_audio(audio_url, filename)




# --- Test Script ---
if __name__ == "__main__":
    # Example lyrics data for autopilot mode
    lyrics_data = {
        "title": "Miracles",
        "lyrics": "[Verse 1]\nI see the light in the darkest night...\n[Chorus]\nMiracles happen when we believe...",
        "genres": "pop | gospel"
    }
    print("\n--- Testing Autopilot Mode ---")
    result_auto = generate_song(mode="autopilot", lyrics_data=lyrics_data, duration=30)
    print("Autopilot result:", result_auto)

    # Attempt to download the generated music file if available
    if result_auto.get("success") and "audio_url" in result_auto:
        download_result = download_music(result_auto["audio_url"], "outputs/autopilot_test_song.mp3")
        print("Autopilot download result:", download_result)
    else:
        print("Autopilot mode did not return a valid audio_url for download.")

    # Example custom prompt for custom mode
    custom_prompt = "A high-energy pop song about chasing dreams and never giving up. Include a catchy chorus."
    print("\n--- Testing Custom Mode ---")
    result_custom = generate_song(mode="custom", custom_prompt=custom_prompt, style="pop", duration=30)
    print("Custom mode result:", result_custom)

    # Attempt to download the generated music file if available
    if result_custom.get("success") and "audio_url" in result_custom:
        download_result = download_music(result_custom["audio_url"], "outputs/custom_test_song.mp3")
        print("Custom mode download result:", download_result)
    else:
        print("Custom mode did not return a valid audio_url for download.")
