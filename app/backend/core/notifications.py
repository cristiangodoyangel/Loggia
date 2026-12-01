import logging
import threading

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def _to_whatsapp(number):
    """Normaliza un número a formato WhatsApp de Twilio (prefijo `whatsapp:`)."""
    number = (number or '').strip()
    if not number:
        return number
    if number.startswith('whatsapp:'):
        return number
    return f'whatsapp:{number}'


def send_email_notification(subject, message):
    """Envía un email de notificación.

    Devuelve True si se envió, False si está desactivado o falló.
    """
    to = getattr(settings, 'RESERVATION_NOTIFY_EMAIL', '')
    if not to:
        logger.info('Notificación email omitida: sin destinatario configurado.')
        return False

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [to],
            fail_silently=False,
        )
        return True
    except Exception as exc:  # noqa: BLE001
        logger.error('Error al enviar notificación email: %s', exc)
        return False


def send_whatsapp_message(to_number, message):
    """Envía un mensaje de WhatsApp vía Twilio.

    Requiere TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN y TWILIO_WHATSAPP_FROM en settings.
    Los números se normalizan a formato `whatsapp:+...` automáticamente.
    Devuelve True si se envió, False si está desactivado o falló.
    """
    sid = getattr(settings, 'TWILIO_ACCOUNT_SID', '')
    token = getattr(settings, 'TWILIO_AUTH_TOKEN', '')
    from_number = _to_whatsapp(getattr(settings, 'TWILIO_WHATSAPP_FROM', ''))
    to_number = _to_whatsapp(to_number)

    if not (sid and token and from_number and to_number):
        logger.info('Notificación WhatsApp omitida: Twilio no configurado.')
        return False

    try:
        from twilio.rest import Client

        client = Client(sid, token)
        client.messages.create(from_=from_number, to=to_number, body=message)
        return True
    except Exception as exc:  # noqa: BLE001
        logger.error('Error al enviar notificación WhatsApp: %s', exc)
        return False


def _build_reservation_message(reservation):
    subject = 'Nueva reserva en Bar Loggia'
    body = (
        f'Nueva reserva recibida:\n'
        f'Nombre: {reservation.name}\n'
        f'Email: {reservation.email}\n'
        f'Teléfono: {reservation.phone}\n'
        f'Fecha: {reservation.date}\n'
        f'Hora: {reservation.time}\n'
        f'Comentarios: {reservation.comments or "—"}'
    )
    return subject, body


def _send_reservation_notifications(subject, body, whatsapp_to):
    send_email_notification(subject, body)
    if whatsapp_to:
        send_whatsapp_message(whatsapp_to, body)


def notify_new_reservation(reservation):
    """Notifica una reserva nueva por email y WhatsApp si están habilitados.

    La notificación está apagada por defecto (ENABLE_RESERVATION_NOTIFICATIONS).
    Se ejecuta en un hilo en segundo plano para no bloquear la respuesta HTTP.
    """
    if not getattr(settings, 'ENABLE_RESERVATION_NOTIFICATIONS', False):
        logger.info('Notificación de reserva omitida: deshabilitada por configuración.')
        return

    subject, body = _build_reservation_message(reservation)
    # Destinatario de la alerta = el bar (número que recibe la notificación).
    whatsapp_to = getattr(settings, 'RESERVATION_NOTIFY_WHATSAPP', '')

    thread = threading.Thread(
        target=_send_reservation_notifications,
        args=(subject, body, whatsapp_to),
        daemon=True,
    )
    thread.start()
