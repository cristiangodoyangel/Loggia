import secrets
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from core.email_service import build_unsubscribe_url, send_marketing_email
from core.models import Coupon, CustomUser, EmailLog


def _generate_code():
    return 'LOG-' + secrets.token_hex(4).upper()


def _birthday_html(user, code):
    unsubscribe = build_unsubscribe_url(user)
    name = (user.first_name or 'amig@').split(' ')[0]
    return (
        f'<p>¡Hola {name}!</p>'
        f'<p>Es tu cumpleaños y en Club Loggia queremos celebrarlo contigo. '
        f'Te regalamos un <strong>2x1 en schops artesanales</strong> de la casa.</p>'
        f'<p style="font-size:1.2em"><strong>Tu código:</strong> {code}</p>'
        f'<p>Muéstralo en la barra dentro de los próximos 30 días.</p>'
        f'<p style="font-size:0.8em;color:#888">'
        f'¿No quieres recibir más correos? <a href="{unsubscribe}">Date de baja aquí</a>.'
        f'</p>'
    )


class Command(BaseCommand):
    help = 'Envía descuentos de cumpleaños a usuarios que cumplen hoy.'

    def handle(self, *args, **options):
        today = date.today()
        users = CustomUser.objects.filter(
            is_active=True,
            marketing_consent=True,
            birth_date__month=today.month,
            birth_date__day=today.day,
        )

        sent = 0
        failed = 0

        for user in users.iterator():
            code = _generate_code()
            Coupon.objects.create(
                user=user,
                code=code,
                kind=Coupon.Kind.BIRTHDAY,
                discount='2x1 en schops artesanales',
                valid_until=today + timedelta(days=30),
            )
            ok = send_marketing_email(
                '¡Feliz cumpleaños! Un regalo de Club Loggia 🎉',
                _birthday_html(user, code),
                '',
                [user.email],
            )
            EmailLog.objects.create(
                campaign=None,
                user=user,
                status=EmailLog.Status.SENT if ok else EmailLog.Status.FAILED,
            )
            if ok:
                sent += 1
            else:
                failed += 1

        self.stdout.write(self.style.SUCCESS(f'Cumpleaños enviados: {sent}, fallidos: {failed}.'))
