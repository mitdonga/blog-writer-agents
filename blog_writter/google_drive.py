import logging
from io import BytesIO

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

from blog_writter import config

logger = logging.getLogger(__name__)

SCOPES = ["https://www.googleapis.com/auth/drive.file"]


def _client_config() -> dict:
    return {
        "web": {
            "client_id": config.GOOGLE_OAUTH_CLIENT_ID,
            "client_secret": config.GOOGLE_OAUTH_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [config.GOOGLE_OAUTH_REDIRECT_URI],
        }
    }


def get_oauth_flow() -> Flow:
    return Flow.from_client_config(
        _client_config(),
        scopes=SCOPES,
        redirect_uri=config.GOOGLE_OAUTH_REDIRECT_URI,
    )


def get_credentials() -> Credentials | None:
    """Load stored credentials, refreshing if expired. Returns None if not yet authenticated."""
    token_file = config.GOOGLE_TOKEN_FILE
    if not token_file.exists():
        return None

    creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_file.write_text(creds.to_json())
        logger.info("Google credentials refreshed and saved.")

    return creds if (creds and creds.valid) else None


def save_credentials(creds: Credentials) -> None:
    config.GOOGLE_TOKEN_FILE.write_text(creds.to_json())
    logger.info("Google credentials saved to %s", config.GOOGLE_TOKEN_FILE)


def upload_markdown_to_drive(filename: str, content: str) -> str:
    """Upload a markdown string to the configured Google Drive folder.

    Returns the webViewLink of the created file.
    Raises RuntimeError if not authenticated.
    """
    creds = get_credentials()
    if creds is None:
        raise RuntimeError(
            "Google Drive is not authenticated. "
            "Visit GET /google_oauth/authorize to start the OAuth flow."
        )

    service = build("drive", "v3", credentials=creds)

    file_metadata = {
        "name": filename,
        "parents": [config.GOOGLE_DRIVE_FOLDER_ID],
        "mimeType": "text/markdown",
    }
    media = MediaIoBaseUpload(
        BytesIO(content.encode("utf-8")),
        mimetype="text/markdown",
        resumable=False,
    )
    file = (
        service.files()
        .create(body=file_metadata, media_body=media, fields="id,webViewLink")
        .execute()
    )

    file_id = file.get("id", "")
    drive_link = file.get("webViewLink", f"https://drive.google.com/file/d/{file_id}/view")
    logger.info("Uploaded '%s' to Google Drive — link: %s", filename, drive_link)
    return drive_link
