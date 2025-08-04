import os
import logging
from typing import Optional

from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle

# If modifying these SCOPES, delete the file token.pickle.
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def get_authenticated_service(client_secrets_file: str = "client_secrets.json", token_file: str = "token.pickle"):
    if not os.path.exists(client_secrets_file):
        raise FileNotFoundError(f"Client secrets file not found: {client_secrets_file}")
    creds = None
    if os.path.exists(token_file):
        with open(token_file, "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_file, "wb") as token:
            pickle.dump(creds, token)
    return build("youtube", "v3", credentials=creds)

def upload_video(
    video_file: str,
    title: str,
    description: str = "",
    tags: Optional[list] = None,
    category_id: str = "22",  # 22 = People & Blogs
    privacy_status: str = "public",
    client_secrets_file: str = "client_secrets.json",
    token_file: str = "token.pickle",
    thumbnail_file: Optional[str] = None
) -> dict:
    """
    Upload a video to YouTube.
    Returns the API response dict.
    """
    logging.info(f"Uploading video: {video_file} (title: {title})")
    youtube = get_authenticated_service(client_secrets_file, token_file)

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categoryId": category_id
        },
        "status": {
            "privacyStatus": privacy_status
        }
    }

    media = MediaFileUpload(video_file, chunksize=-1, resumable=True)

    request = youtube.videos().insert(
        part=",".join(body.keys()),
        body=body,
        media_body=media
    )

    response = None
    try:
        response = request.execute()
        logging.info(f"Upload successful: {response}")
        video_id = response.get("id")
        # Set thumbnail if provided and upload succeeded
        if thumbnail_file and video_id:
            logging.info(f"Uploading thumbnail: {thumbnail_file} for video ID: {video_id}")
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail_file)
            ).execute()
            logging.info("Thumbnail uploaded successfully.")
    except Exception as e:
        logging.error(f"Upload failed: {e}")
        raise
    return response

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Upload a video to YouTube.")
    parser.add_argument("video_file", help="Path to the video file (mp4)")
    parser.add_argument("--title", required=True, help="Video title")
    parser.add_argument("--description", default="", help="Video description")
    parser.add_argument("--tags", nargs="*", default=[], help="Comma-separated tags")
    parser.add_argument("--category_id", default="22", help="YouTube category ID")
    parser.add_argument("--privacy_status", default="public", choices=["public", "private", "unlisted"], help="Privacy status")
    parser.add_argument("--client_secrets", default="client_secret.com.json", help="Path to client_secret.com.json")
    parser.add_argument("--token_file", default="token.pickle", help="Path to token.pickle")
    parser.add_argument("--thumbnail", default=None, help="Path to thumbnail image (jpg/png)")
    args = parser.parse_args()

    upload_video(
        video_file=args.video_file,
        title=args.title,
        description=args.description,
        tags=args.tags,
        category_id=args.category_id,
        privacy_status=args.privacy_status,
        client_secrets_file=args.client_secrets,
        token_file=args.token_file,
        thumbnail_file=args.thumbnail
    )


