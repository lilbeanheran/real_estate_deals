from twilio.rest import Client
import os
from dotenv import load_dotenv

load_dotenv()

client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)

message = client.messages.create(
    from_=os.getenv("TWILIO_WHATSAPP_NUMBER"),
    to=os.getenv("YOUR_WHATSAPP_NUMBER"),
    body="🚀 Opportunity Hunter is live."
)

print("Message SID:", message.sid)