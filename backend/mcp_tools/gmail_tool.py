import base64
from email.mime.text import MIMEText
import os
import pickle

from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly', 'https://www.googleapis.com/auth/gmail.send', 'https://www.googleapis.com/auth/calendar']

# ✅ Use absolute paths relative to the script's directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH = os.path.join(BASE_DIR, "token.pkl")
# credentials.json is in the root directory
CREDENTIALS_PATH = os.path.join(os.path.dirname(BASE_DIR), "credentials.json")

def get_creds():
    creds = None
    print("DEBUG [Gmail]: Starting authentication flow...")

    if os.path.exists(TOKEN_PATH):
        print(f"DEBUG [Gmail]: Loading token from {TOKEN_PATH}")
        with open(TOKEN_PATH, "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            from google.auth.transport.requests import Request
            from google.auth.exceptions import RefreshError
            print("DEBUG [Gmail]: Token expired, attempting to refresh...")
            try:
                creds.refresh(Request())
            except RefreshError as e:
                print(f"DEBUG [Gmail]: Token refresh failed (revoked or expired): {e}")
                if os.path.exists(TOKEN_PATH):
                    os.remove(TOKEN_PATH)
                creds = None
        else:
            print(f"DEBUG [Gmail]: No valid token found, reading {CREDENTIALS_PATH}")
            if not os.path.exists(CREDENTIALS_PATH):
                raise FileNotFoundError(f"Credentials file not found at {CREDENTIALS_PATH}")
                
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_PATH, SCOPES
            )

            # Run local server for browser-based auth
            try:
                print("DEBUG [Gmail]: Starting local server for OAuth...")
                # Try to open browser automatically
                creds = flow.run_local_server(port=0)
            except Exception as e:
                print(f"DEBUG [Gmail]: Could not automatically open a browser: {e}")
                print("DEBUG [Gmail]: 👉 Please visit the URL below manually.")
                # This will print the URL and wait for the callback
                creds = flow.run_local_server(port=0, open_browser=False)

        with open(TOKEN_PATH, "wb") as token:
            print(f"DEBUG [Gmail]: Saving new token to {TOKEN_PATH}")
            pickle.dump(creds, token)
    
    return creds

def get_gmail_service():
    print("DEBUG [Gmail]: Building service...")
    creds = get_creds()
    return build("gmail", "v1", credentials=creds)

def send_mail(to: str, subject: str, body: str) -> str:
    """Send an email using Gmail API"""
    print(f"DEBUG [Gmail]: Executing send_mail (to={to})")
    try:
        service = get_gmail_service()
        message = MIMEText(body)
        message['to'] = to
        message['subject'] = subject
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        send_message = service.users().messages().send(
            userId="me",
            body={"raw": raw_message}
        ).execute()
        return f"Email sent successfully! Message ID: {send_message['id']}"
    except Exception as e:
        return f"Error sending email: {str(e)}"

def search_messages(query: str) -> str:
    """Search for messages matching the query"""
    print(f"🔥 search_messages called: query={query}")
    try:
        service = get_gmail_service()
        results = service.users().messages().list(userId='me', q=query, maxResults=5).execute()
        messages = results.get('messages', [])
        
        if not messages:
            return "No messages found for the given query."
        
        summary = []
        for msg in messages:
            msg_data = service.users().messages().get(userId='me', id=msg['id'], format='metadata', metadataHeaders=['Subject', 'From', 'Date']).execute()
            headers = msg_data.get('payload', {}).get('headers', [])
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown Date')
            summary.append(f"ID: {msg['id']} | From: {sender} | Subject: {subject} | Date: {date}")
        
        return "\n".join(summary)
    except Exception as e:
        return f"Error searching messages: {str(e)}"

def read_message(message_id: str) -> str:
    """Read the content of a specific message by its ID"""
    print(f"🔥 read_message called: id={message_id}")
    try:
        service = get_gmail_service()
        message = service.users().messages().get(userId='me', id=message_id, format='full').execute()
        
        payload = message.get('payload', {})
        headers = payload.get('headers', [])
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
        
        body = ""
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data')
                    if data:
                        body += base64.urlsafe_b64decode(data).decode()
        else:
            data = payload.get('body', {}).get('data')
            if data:
                body = base64.urlsafe_b64decode(data).decode()
        
        return f"From: {sender}\nSubject: {subject}\n\n{body}"
    except Exception as e:
        return f"Error reading message: {str(e)}"

def list_unread_emails(max_results: int = 5) -> str:
    """Fetch a list of unread emails with snippets and headers."""
    print(f"DEBUG [Gmail]: Executing list_unread_emails (max={max_results})")
    try:
        service = get_gmail_service()
        results = service.users().messages().list(userId='me', q='is:unread', maxResults=max_results).execute()
        messages = results.get('messages', [])
        
        if not messages:
            return "No unread emails found."
            
        summary = []
        for msg in messages:
            m = service.users().messages().get(userId='me', id=msg['id'], format='metadata', metadataHeaders=['Subject', 'From']).execute()
            headers = m.get('payload', {}).get('headers', [])
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
            snippet = m.get('snippet', '')
            
            summary.append(f"ID: {msg['id']}\nFrom: {sender}\nSubject: {subject}\nSnippet: {snippet}\n---")
            
        return "\n".join(summary)
    except Exception as e:
        return f"Error listing unread emails: {e}"              