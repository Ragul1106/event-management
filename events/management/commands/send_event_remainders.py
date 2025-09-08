from django.core.management.base import BaseCommand
from django.utils import timezone
from django.conf import settings
from django.core.mail import send_mail
from datetime import timedelta
from events.models import Event, Registration

class Command(BaseCommand):
    help = "Send email reminders to users registered for events happening in X days."

    def add_arguments(self, parser):
        parser.add_argument(
            "--days",
            type=int,
            default=1,
            help="Number of days before the event to send reminder (default: 1)",
        )

    def handle(self, *args, **options):
        days = options["days"]
        target_date = (timezone.now() + timedelta(days=days)).date()
        events = Event.objects.filter(date__date=target_date)
        total_sent = 0
        for event in events:
            regs = Registration.objects.filter(event=event, status=Registration.STATUS_REGISTERED).select_related("user")
            for reg in regs:
                if not reg.user.email:
                    continue
                subject = f"Reminder: {event.title} in {days} day(s)"
                message = (
                    f"Hello {reg.user.username},\n\n"
                    f"This is a reminder that you're registered for '{event.title}' occurring on {event.date}.\n\n"
                    "See you there!\n"
                )
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [reg.user.email], fail_silently=True)
                total_sent += 1
        self.stdout.write(self.style.SUCCESS(f"Reminders sent: {total_sent}"))
