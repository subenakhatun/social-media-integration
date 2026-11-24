
import requests
from django.conf import settings


def send_whatsapp_message(to, message=None):

    url = f"https://graph.facebook.com/v26.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }

    if message:
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {
                "body": message
            }
        }
    else:
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "template",
            "template": {
                "name": "hello_world",
                "language": {
                    "code": "en_US"
                }
            }
        }
    print("WhatsApp Payload Type:", payload.get('type'))
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    return response.json()
