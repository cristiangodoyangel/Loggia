from django.core.management.base import BaseCommand
from django.utils import timezone

from core.email_service import send_marketing_email
from core.models import Campaign, CustomUser, EmailLog


class Command(BaseCommand):
    help = 'Envía una campaña de marketing a usuarios con consentimiento.'

    def add_arguments(self, parser):
        parser.add_argument('--campaign-id', type=int, help='ID de la campaña a enviar')
        parser.add_argument('--subject', type=str, help='Asunto (si no hay campaña)')
        parser.add_argument('--body', type=str, help='Cuerpo HTML (si no hay campaña)')
        parser.add_argument('--text', type=str, default='', help='Cuerpo en texto plano')

    def handle(self, *args, **options):
        campaign_id = options.get('campaign_id')
        subject = options.get('subject')
        body = options.get('body')
        text = options.get('text') or ''

        campaign = None
        if campaign_id:
            try:
                campaign = Campaign.objects.get(pk=campaign_id)
            except Campaign.DoesNotExist:
                self.stderr.write(self.style.ERROR('Campaña no encontrada.'))
                return
            subject = campaign.subject
            body = campaign.body_html
            text = campaign.body_text
        elif not subject or not body:
            self.stderr.write(self.style.ERROR('Debes indicar --subject y --body, o --campaign-id.'))
            return

        users = CustomUser.objects.filter(is_active=True, marketing_consent=True)
        sent = 0
        failed = 0

        for user in users.iterator():
            ok = send_marketing_email(subject, body, text, [user.email])
            EmailLog.objects.create(
                campaign=campaign,
                user=user,
                status=EmailLog.Status.SENT if ok else EmailLog.Status.FAILED,
            )
            if ok:
                sent += 1
            else:
                failed += 1

        if campaign:
            campaign.status = Campaign.Status.SENT
            campaign.sent_at = timezone.now()
            campaign.sent_count = sent
            campaign.save(update_fields=['status', 'sent_at', 'sent_count'])

        self.stdout.write(self.style.SUCCESS(f'Enviados: {sent}, fallidos: {failed}.'))
