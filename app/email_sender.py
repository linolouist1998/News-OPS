import requests
from app.config import required
from app.news_collector import UpstreamError


def send_email(subject, body, recipient):
    headers = {'accept': 'application/json', 'content-type': 'application/json',
               'api-key': required('BREVO_API_KEY')}
    payload = {'sender': {'name': 'News OPS', 'email': required('SENDER_EMAIL')},
               'to': [{'email': recipient}], 'subject': subject, 'textContent': body}
    try:
        response = requests.post('https://api.brevo.com/v3/smtp/email',
                                 headers=headers, json=payload, timeout=(5, 30))
    except requests.RequestException:
        raise UpstreamError('Brevo request failed; delivery outcome may be uncertain') from None
    if response.status_code != 201:
        raise UpstreamError(f'Brevo returned HTTP {response.status_code}')
    return True  # Accepted by provider, not proof of inbox delivery.
