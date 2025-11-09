# app/freshness.py
import os
import pickle
import base64
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from .agents import process_email

# Gmail API scope: Read-only access to unread emails
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly', 'https://www.googleapis.com/auth/gmail.modify']

def _get_gmail_service():
    """Authenticate with Gmail API and return service object"""
    creds = None
    token_path = os.getenv("GMAIL_TOKEN", "gmail_token.json")
    client_secret = os.getenv("GMAIL_CLIENT_SECRET", "client_secret.json")

    # Load saved credentials
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    # If no valid credentials, start OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired Gmail token...")
            creds.refresh(Request())
        else:
            print("Starting Gmail OAuth flow...")
            print("A browser window will open. Please sign in and allow access.")
            flow = InstalledAppFlow.from_client_secrets_file(client_secret, SCOPES)
            creds = flow.run_local_server(
                host="localhost",
                port=8000,
                authorization_prompt_message="Please authorize Zero-Click CRM:",
                success_message="You can close this tab.",
                open_browser=True
            )

        # Save credentials for next run
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
        print(f"Gmail token saved to: {token_path}")

    return build('gmail', 'v1', credentials=creds)

def poll_gmail():
    """Poll unread emails and process them into CRM contacts"""
    try:
        service = _get_gmail_service()
        print("Polling Gmail for unread messages...")

        # Get unread messages
        results = service.users().messages().list(userId='me', q='is:unread').execute()
        messages = results.get('messages', [])

        if not messages:
            print("No unread emails found.")
            return

        processed_count = 0
        for msg in messages:
            msg_id = msg['id']
            m = service.users().messages().get(userId='me', id=msg_id).execute()

            # Extract email body
            payload = m['payload']
            body = ""

            if 'parts' in payload:
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain':
                        data = part['body'].get('data', '')
                        if data:
                            body = base64.urlsafe_b64decode(data).decode('utf-8')
                        break
            else:
                data = payload['body'].get('data', '')
                if data:
                    body = base64.urlsafe_b64decode(data).decode('utf-8')

            if not body.strip():
                print(f"Skipping empty email: {msg_id}")
                continue

            # Process as CRM contact
            print(f"Processing email: {body[:100]}...")
            process_email(body)

            # Mark as read
            service.users().messages().modify(
                userId='me',
                id=msg_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()

            processed_count += 1

        print(f"Successfully processed {processed_count} email(s).")

    except Exception as e:
        print(f"[ERROR] Gmail poll failed: {e}")
        raise e