"""Gmail API handler for email notifications"""
import logging
import pickle
import os
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from base64 import urlsafe_b64encode
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.api_python_client import discovery
from config.settings import settings

logger = logging.getLogger(__name__)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.send']


class GmailClient:
    """Gmail API client for sending emails"""
    
    def __init__(self):
        self.service = None
        self.credentials = None
        self.initialize()
    
    def initialize(self):
        """Initialize Gmail API service"""
        try:
            creds_path = Path(settings.GMAIL_CREDENTIALS_FILE)
            token_path = Path(settings.GMAIL_TOKEN_FILE)
            
            # Load or refresh credentials
            if token_path.exists():
                self.credentials = Credentials.from_authorized_user_file(token_path, SCOPES)
            elif creds_path.exists():
                flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
                self.credentials = flow.run_local_server(port=0)
                # Save credentials for future use
                token_path.parent.mkdir(parents=True, exist_ok=True)
                with open(token_path, 'w') as f:
                    f.write(self.credentials.to_json())
            else:
                logger.warning(f"Gmail credentials file not found: {creds_path}")
                return
            
            # Refresh if expired
            if self.credentials.expired and self.credentials.refresh_token:
                self.credentials.refresh(Request())
            
            # Build Gmail service
            self.service = discovery.build('gmail', 'v1', credentials=self.credentials)
            logger.info("✓ Gmail API initialized")
        
        except Exception as e:
            logger.error(f"✗ Failed to initialize Gmail API: {e}")
            logger.info("Email notifications will be disabled.")
    
    def send_email(self, to_email: str, subject: str, body: str, html: str = None) -> bool:
        """
        Send email via Gmail API
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            html: HTML version of email body (optional)
            
        Returns:
            success: True if email was sent successfully
        """
        if not self.service:
            logger.warning("Gmail service not available")
            return False
        
        try:
            # Create message
            message = MIMEMultipart('alternative')
            message['To'] = to_email
            message['Subject'] = subject
            
            # Add plain text part
            message.attach(MIMEText(body, 'plain'))
            
            # Add HTML part if provided
            if html:
                message.attach(MIMEText(html, 'html'))
            
            # Encode message
            raw_message = urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send message
            send_message = {'raw': raw_message}
            self.service.users().messages().send(userId='me', body=send_message).execute()
            
            logger.info(f"✓ Email sent to {to_email}")
            return True
        
        except Exception as e:
            logger.error(f"✗ Error sending email: {e}")
            return False


def create_meeting_summary_email(meeting_data: dict) -> tuple:
    """
    Create meeting summary email
    
    Args:
        meeting_data: Dictionary with meeting information
        
    Returns:
        subject, body, html: Email subject and body
    """
    title = meeting_data.get('title', 'Meeting')
    summary = meeting_data.get('executive_summary', '')
    action_items = meeting_data.get('action_items', [])
    decisions = meeting_data.get('decisions', [])
    
    subject = f"Meeting Summary: {title}"
    
    # Plain text body
    body = f"""
Meeting Summary: {title}

EXECUTIVE SUMMARY
{summary}

ACTION ITEMS
"""
    for item in action_items[:5]:
        body += f"- {item['task']} (Owner: {item.get('owner', 'Unassigned')}, Priority: {item.get('priority', 'Medium')})\n"
    
    body += "\nDECISIONS\n"
    for decision in decisions[:5]:
        body += f"- {decision['decision']}\n"
    
    # HTML body
    html = f"""
<html>
    <body style="font-family: Arial, sans-serif; color: #333;">
        <h1 style="color: #1f77b4;">Meeting Summary: {title}</h1>
        
        <h2>Executive Summary</h2>
        <p>{summary}</p>
        
        <h2>Action Items</h2>
        <ul>
    """
    
    for item in action_items[:5]:
        html += f"""<li>
            <strong>{item['task']}</strong><br>
            Owner: {item.get('owner', 'Unassigned')} | 
            Priority: {item.get('priority', 'Medium')}<br>
            Status: {item.get('status', 'Pending')}
        </li>"""
    
    html += """
        </ul>
        
        <h2>Decisions</h2>
        <ul>
    """
    
    for decision in decisions[:5]:
        html += f"<li>{decision['decision']}</li>"
    
    html += """
        </ul>
        
        <footer style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ccc; font-size: 12px; color: #666;">
            <p>This email was automatically generated by AI Meeting Assistant</p>
        </footer>
    </body>
</html>
"""
    
    return subject, body, html


def send_meeting_summary_email(to_email: str, meeting_data: dict) -> bool:
    """
    Send meeting summary email
    
    Args:
        to_email: Recipient email
        meeting_data: Meeting information
        
    Returns:
        success: True if email was sent
    """
    try:
        subject, body, html = create_meeting_summary_email(meeting_data)
        
        gmail = GmailClient()
        return gmail.send_email(to_email, subject, body, html)
    
    except Exception as e:
        logger.error(f"Error sending meeting summary email: {e}")
        return False
