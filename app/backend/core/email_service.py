import json
import logging
import urllib.request

from django.conf import settings
from django.core import signing
from django.core.mail import EmailMultiAlternatives
from django.utils import timezone

from .models import Campaign, CustomUser, EmailLog

logger = logging.getLogger(__name__)


def send_transactional_email(subject, html_body, text_body='', to_list=None, from_email=None):
    """Envía un correo transaccional vía SMTP (Zoho Mail).

    Devuelve True si se envió, False en caso contrario.
    """
    to_list = [e for e in (to_list or []) if e]
    if not to_list:
        logger.info('Email transaccional omitido: sin destinatarios.')
        return False

    from_email = from_email or settings.DEFAULT_FROM_EMAIL
    try:
        msg = EmailMultiAlternatives(subject, text_body or html_body, from_email, to_list)
        msg.attach_alternative(html_body, 'text/html')
        msg.send()
        return True
    except Exception as exc:  # noqa: BLE001
        logger.error('Error enviando email transaccional: %s', exc)
        return False


def send_marketing_email(subject, html_body, text_body='', to_list=None):
    """Envía un correo de marketing vía API de Brevo.

    Devuelve True si se envió, False si no está configurado o falló.
    """
    to_list = [e for e in (to_list or []) if e]
    if not to_list:
        logger.info('Email de marketing omitido: sin destinatarios.')
        return False

    api_key = getattr(settings, 'BREVO_API_KEY', '')
    sender = getattr(settings, 'BREVO_SENDER_EMAIL', '')
    sender_name = getattr(settings, 'BREVO_SENDER_NAME', 'Club Loggia')

    if not api_key or not sender:
        logger.warning('Brevo no configurado (BREVO_API_KEY / BREVO_SENDER_EMAIL).')
        return False

    payload = {
        'sender': {'name': sender_name, 'email': sender},
        'to': [{'email': email} for email in to_list],
        'subject': subject,
        'htmlContent': html_body,
    }
    if text_body:
        payload['textContent'] = text_body

    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        'https://api.brevo.com/v3/smtp/email',
        data=data,
        method='POST',
        headers={
            'accept': 'application/json',
            'api-key': api_key,
            'content-type': 'application/json',
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status < 300:
                return True
            logger.error('Brevo devolvió status %s', resp.status)
            return False
    except Exception as exc:  # noqa: BLE001
        logger.error('Error enviando email de marketing: %s', exc)
        return False


def send_campaign(campaign):
    """Envía una campaña de marketing a todos los suscriptores con consentimiento.

    Devuelve una tupla (enviados, fallidos).
    """
    users = CustomUser.objects.filter(is_active=True, marketing_consent=True)
    sent = 0
    failed = 0

    for user in users.iterator():
        ok = send_marketing_email(
            campaign.subject,
            campaign.body_html,
            campaign.body_text,
            [user.email],
        )
        EmailLog.objects.create(
            campaign=campaign,
            user=user,
            status=EmailLog.Status.SENT if ok else EmailLog.Status.FAILED,
        )
        if ok:
            sent += 1
        else:
            failed += 1

    campaign.status = Campaign.Status.SENT
    campaign.sent_at = timezone.now()
    campaign.sent_count = sent
    campaign.save(update_fields=['status', 'sent_at', 'sent_count'])
    return sent, failed


def build_unsubscribe_url(user):
    """Construye el enlace de baja de las comunicaciones de marketing."""
    token = signing.dumps(user.pk)
    base = getattr(settings, 'PUBLIC_API_URL', 'http://localhost:8000/api').rstrip('/')
    return f'{base}/unsubscribe/{token}/'
