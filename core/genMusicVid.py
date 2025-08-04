#!/usr/bin/env python3
"""
RotorVideos API Script for Video Generation
==========================================

This script uses the RotorVideos.com API to generate videos based on lyrics and media assets.
It supports creating different types of videos including Canvas videos for Spotify and music videos.

Requirements:
- requests library: pip install requests
- python-dotenv library: pip install python-dotenv
- RotorVideos API credentials (client_id and client_secret)

Usage:
    python rotor_video_generator.py --track-name "My Song" --artist "My Artist" --audio-url "http://example.com/song.mp3" --image-url "http://example.com/artwork.jpg"
"""

import os
import sys
import time
import json
import base64
import argparse
import logging
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin

try:
    import requests
    from dotenv import load_dotenv
except ImportError as e:
    print(f"Missing required dependencies: {e}")
    print("Please install with: pip install requests python-dotenv")
    sys.exit(1)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class RotorVideosAPI:
    """
    RotorVideos API client for generating music videos and canvas videos.
    """
    
    def __init__(self, client_id: str, client_secret: str, base_url: str = "https://api.rotorvideos.com"):
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = base_url
        self.partner_access_token = None
        self.user_access_token = None
        
    def _make_request(self, method: str, endpoint: str, headers: Dict = None, data: Dict = None, params: Dict = None) -> requests.Response:
        """Make HTTP request to the API."""
        url = urljoin(self.base_url, endpoint)
        
        default_headers = {'Content-Type': 'application/json'}
        if headers:
            default_headers.update(headers)
            
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=default_headers,
                json=data if data else None,
                params=params
            )
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Response: {e.response.text}")
            raise
    
    def authenticate_partner(self) -> str:
        """Get partner access token using client credentials."""
        logger.info("Authenticating with partner credentials...")
        
        # Create basic auth header
        credentials = f"{self.client_id}:{self.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        
        headers = {
            'Authorization': f'Basic {encoded_credentials}',
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        response = requests.post(
            f"{self.base_url}/oauth/token",
            headers=headers,
            data={'grant_type': 'client_credentials'}
        )
        response.raise_for_status()
        
        token_data = response.json()
        self.partner_access_token = token_data['access_token']
        logger.info("Partner authentication successful")
        return self.partner_access_token
    
    def register_user(self, user_id: str) -> str:
        """Register or get user access token."""
        if not self.partner_access_token:
            self.authenticate_partner()
            
        logger.info(f"Registering user: {user_id}")
        
        headers = {'Authorization': f'Bearer {self.partner_access_token}'}
        data = {
            "data": {
                "type": "user",
                "attributes": {
                    "remote_user_id": user_id
                }
            }
        }
        
        response = self._make_request('POST', '/api/partner/v1/register', headers=headers, data=data)
        user_data = response.json()
        
        self.user_access_token = user_data['data']['attributes']['access_token']
        logger.info("User registration successful")
        return self.user_access_token
    
    def create_track(self, track_id: str, track_name: str, audio_url: str) -> Dict:
        """Create a track in the system."""
        if not self.user_access_token:
            raise ValueError("User must be authenticated first")
            
        logger.info(f"Creating track: {track_name}")
        
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        data = {
            "data": {
                "attributes": {
                    "id": track_id,
                    "name": track_name,
                    "url": audio_url
                }
            }
        }
        
        response = self._make_request('POST', '/api/partner/v1/tracks', headers=headers, data=data)
        return response.json()
    
    def add_artwork(self, track_id: str, artwork_url: str) -> Dict:
        """Add artwork to a track."""
        if not self.user_access_token:
            raise ValueError("User must be authenticated first")
            
        logger.info(f"Adding artwork to track: {track_id}")
        
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        data = {
            "data": {
                "attributes": {
                    "url": artwork_url
                }
            }
        }
        
        response = self._make_request('POST', f'/api/partner/v1/tracks/{track_id}/artwork', headers=headers, data=data)
        return response.json()
    
    def get_track(self, track_id: str) -> Dict:
        """Get track details."""
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        response = self._make_request('GET', f'/api/partner/v1/tracks/{track_id}', headers=headers)
        return response.json()
    
    def get_styles(self) -> Dict:
        """Get available video styles."""
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        response = self._make_request('GET', '/api/partner/v1/styles', headers=headers)
        return response.json()
    
    def create_trailers(self, track_id: str) -> Dict:
        """Create trailers for a track to preview different styles."""
        logger.info(f"Creating trailers for track: {track_id}")
        
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        response = self._make_request('POST', f'/api/partner/v1/tracks/{track_id}/trailers', headers=headers)
        return response.json()
    
    def get_trailers(self, track_id: str) -> Dict:
        """Get trailers for a track."""
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        response = self._make_request('GET', f'/api/partner/v1/tracks/{track_id}/trailers', headers=headers)
        return response.json()
    
    def create_preview(self, track_id: str, style_id: int) -> Dict:
        """Create preview videos for a specific style."""
        logger.info(f"Creating preview for track {track_id} with style {style_id}")
        
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        data = {
            "data": {
                "attributes": {
                    "style_id": style_id
                }
            }
        }
        
        response = self._make_request('POST', f'/api/partner/v1/tracks/{track_id}/previews', headers=headers, data=data)
        return response.json()
    
    def get_previews(self, track_id: str, style_id: int) -> Dict:
        """Get preview videos for a track and style."""
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        response = self._make_request('GET', f'/api/partner/v1/tracks/{track_id}/previews/{style_id}', headers=headers)
        return response.json()
    
    def create_final_video(self, track_id: str, style_id: int, variant_id: int) -> Dict:
        """Create the final HD video."""
        logger.info(f"Creating final video for track {track_id} with style {style_id} and variant {variant_id}")
        
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        data = {
            "data": {
                "attributes": {
                    "style_id": style_id,
                    "variant_id": variant_id
                }
            }
        }
        
        response = self._make_request('POST', f'/api/partner/v1/tracks/{track_id}/videos', headers=headers, data=data)
        return response.json()
    
    def get_final_video(self, track_id: str, variant_id: int) -> Dict:
        """Get final video status and URL."""
        headers = {'Authorization': f'Bearer {self.user_access_token}'}
        response = self._make_request('GET', f'/api/partner/v1/tracks/{track_id}/videos/{variant_id}', headers=headers)
        return response.json()
    
    def wait_for_video_completion(self, track_id: str, variant_id: int, timeout: int = 300) -> Optional[Dict]:
        """Wait for video processing to complete."""
        logger.info("Waiting for video processing to complete...")
        
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                result = self.get_final_video(track_id, variant_id)
                outputs = result.get('data', {}).get('attributes', {}).get('outputs', [])
                
                if outputs:
                    output = outputs[0]
                    progress = output.get('progress', 0)
                    logger.info(f"Video progress: {progress}%")
                    
                    if progress == 100 and output.get('video_url'):
                        logger.info("Video processing completed!")
                        return result
                
                time.sleep(10)  # Wait 10 seconds before checking again
                
            except Exception as e:
                logger.warning(f"Error checking video status: {e}")
                time.sleep(10)
        
        logger.warning("Video processing timeout reached")
        return None

class RotorVideoGenerator:
    """
    High-level interface for generating videos with RotorVideos API.
    """
    
    def __init__(self, client_id: str, client_secret: str):
        self.api = RotorVideosAPI(client_id, client_secret)
        
    def generate_video(self, 
                      user_id: str,
                      track_id: str, 
                      track_name: str, 
                      artist_name: str,
                      audio_url: str, 
                      artwork_url: str = None,
                      style_preference: str = None,
                      aspect_ratio: str = "16x9") -> Dict:
        """
        Generate a video with the given parameters.
        
        Args:
            user_id: Unique user identifier
            track_id: Unique track identifier
            track_name: Name of the track
            artist_name: Name of the artist
            audio_url: URL to the audio file
            artwork_url: URL to the artwork image (optional)
            style_preference: Preferred video style name (optional)
            aspect_ratio: Video aspect ratio ("16x9", "9x16", "1x1")
            
        Returns:
            Dictionary containing video information and download URL
        """
        
        try:
            # Step 1: Authenticate
            self.api.authenticate_partner()
            self.api.register_user(user_id)
            
            # Step 2: Create track
            self.api.create_track(track_id, track_name, audio_url)
            
            # Step 3: Add artwork if provided
            if artwork_url:
                self.api.add_artwork(track_id, artwork_url)
            
            # Step 4: Wait for track processing
            logger.info("Waiting for track processing...")
            time.sleep(10)
            
            # Step 5: Get available styles
            styles_data = self.api.get_styles()
            styles = styles_data.get('data', [])
            
            if not styles:
                raise ValueError("No video styles available")
            
            # Step 6: Select style and variant
            selected_style = None
            selected_variant = None
            
            if style_preference:
                # Look for preferred style
                for style in styles:
                    if style_preference.lower() in style['attributes']['title'].lower():
                        selected_style = style
                        break
            
            if not selected_style:
                # Use first available style
                selected_style = styles[0]
            
            # Find variant with desired aspect ratio
            variants = selected_style['attributes']['variants']
            for variant in variants:
                if variant['aspect_ratio'] == aspect_ratio:
                    selected_variant = variant
                    break
            
            if not selected_variant:
                # Use first available variant
                selected_variant = variants[0]
            
            logger.info(f"Selected style: {selected_style['attributes']['title']}")
            logger.info(f"Selected variant: {selected_variant['title']} ({selected_variant['aspect_ratio']})")
            
            # Step 7: Create final video
            style_id = selected_style['attributes']['id']
            variant_id = selected_variant['id']
            
            video_result = self.api.create_final_video(track_id, style_id, variant_id)
            
            # Step 8: Wait for completion
            final_result = self.api.wait_for_video_completion(track_id, variant_id)
            
            if final_result:
                output = final_result['data']['attributes']['outputs'][0]
                return {
                    'success': True,
                    'video_url': output['video_url'],
                    'title': output['title'],
                    'duration': output['duration'],
                    'aspect_ratio': output['aspect_ratio'],
                    'style': selected_style['attributes']['title'],
                    'track_name': track_name,
                    'artist_name': artist_name
                }
            else:
                return {
                    'success': False,
                    'error': 'Video processing timeout or failed'
                }
                
        except Exception as e:
            logger.error(f"Video generation failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }

def download_video(video_url: str, filename: str) -> bool:
    """Download a video from a URL."""
    try:
        response = requests.get(video_url, stream=True)
        response.raise_for_status()
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        logger.info(f"Video downloaded successfully: {filename}")
        return True
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to download video: {e}")
        return False

def main():
    """Main function to run the script from command line."""
    parser = argparse.ArgumentParser(description='Generate videos using RotorVideos API')
    parser.add_argument('--client-id', help='RotorVideos client ID (or set ROTOR_CLIENT_ID env var)')
    parser.add_argument('--client-secret', help='RotorVideos client secret (or set ROTOR_CLIENT_SECRET env var)')
    parser.add_argument('--user-id', required=True, help='Unique user identifier')
    parser.add_argument('--track-id', required=True, help='Unique track identifier')
    parser.add_argument('--track-name', required=True, help='Name of the track')
    parser.add_argument('--artist-name', required=True, help='Name of the artist')
    parser.add_argument('--audio-url', required=True, help='URL to the audio file')
    parser.add_argument('--artwork-url', help='URL to the artwork image')
    parser.add_argument('--style', help='Preferred video style (e.g., "Vinyl", "Horizon")')
    parser.add_argument('--aspect-ratio', choices=['16x9', '9x16', '1x1'], default='16x9', 
                       help='Video aspect ratio')
    parser.add_argument('--output', help='Output file to save video information JSON')
    
    args = parser.parse_args()
    
    # Get credentials
    client_id = args.client_id or os.getenv('ROTOR_CLIENT_ID')
    client_secret = args.client_secret or os.getenv('ROTOR_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        print("Error: RotorVideos API credentials required")
        print("Set ROTOR_CLIENT_ID and ROTOR_CLIENT_SECRET environment variables")
        print("or use --client-id and --client-secret arguments")
        sys.exit(1)
    
    # Create generator and generate video
    generator = RotorVideoGenerator(client_id, client_secret)
    
    result = generator.generate_video(
        user_id=args.user_id,
        track_id=args.track_id,
        track_name=args.track_name,
        artist_name=args.artist_name,
        audio_url=args.audio_url,
        artwork_url=args.artwork_url,
        style_preference=args.style,
        aspect_ratio=args.aspect_ratio
    )
    
    # Output results
    if result['success']:
        print("\n✅ Video generated successfully!")
        print(f"🎵 Track: {result['track_name']} by {result['artist_name']}")
        print(f"🎨 Style: {result['style']}")
        print(f"📐 Aspect Ratio: {result['aspect_ratio']}")
        print(f"⏱️  Duration: {result['duration']} seconds")
        print(f"🔗 Download URL: {result['video_url']}")
        
        if args.output:
            with open(args.output, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"📄 Results saved to: {args.output}")
    else:
        print(f"\n❌ Video generation failed: {result['error']}")
        sys.exit(1)

if __name__ == "__main__":
    main()