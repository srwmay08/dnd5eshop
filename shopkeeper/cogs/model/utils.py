import os
from pathlib import Path
import gspread
from google.oauth2.service_account import Credentials

def get_sheets_client():
    # Define paths relative to your project or secrets folder
    base_dir = Path(__file__).resolve().parent.parent.parent.parent
    creds_path = base_dir / 'secrets' / 'client_secret.json'
    token_path = base_dir / 'secrets' / 'authorized_user.json'

    # gspread.oauth handles user authentication via OAuth client_secret.json
    return gspread.oauth(
        credentials_filename=str(creds_path),
        authorized_user_filename=str(token_path)
    )