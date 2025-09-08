from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Registration
from django.contrib.auth import get_user_model

User = get_user_model()

@receiver(post_save, sender=User)
def send_welcome_email(sender, instance, created, **kwargs):
    """
    Send a plain-text welcome email when a new user account is created.
    """
    if not created:
        return
    if not instance.email:
        return

    subject = "Welcome to EventManager"
    message = (
        f"Hello {instance.username},\n\n"
        "Your account has been successfully created at EventManager.\n\n"
        "You can now log in, create events, and register for upcoming ones.\n\n"
        "Thanks,\n"
        "The EventManager Team"
    )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@example.com")
    send_mail(subject, message, from_email, [instance.email], fail_silently=True)


@receiver(post_save, sender=Registration)
def registration_created_or_updated(sender, instance, created, **kwargs):
    """
    Send email notifications on new registrations (or when status changes to registered).
    """
    if instance.status != Registration.STATUS_REGISTERED:
        return

    # send confirmation to user
    user_email = instance.user.email
    event = instance.event
    subject_user = f"Registration confirmed: {event.title}"
    message_user = (
        f"Hi {instance.user.username},\n\n"
        f"You are successfully registered for '{event.title}' on {event.date}.\n\n"
        "If you can't attend, you can unregister from the event page.\n\n"
        "Thanks."
    )
    if user_email:
        send_mail(subject_user, message_user, settings.DEFAULT_FROM_EMAIL, [user_email], fail_silently=True)

    # notify organizer
    organizer_email = event.organizer.email
    subject_org = f"New registration for your event: {event.title}"
    message_org = (
        f"Hi {event.organizer.username},\n\n"
        f"{instance.user.username} ({instance.user.email}) registered for '{event.title}' scheduled on {event.date}.\n\n"
    )
    if organizer_email:
        send_mail(subject_org, message_org, settings.DEFAULT_FROM_EMAIL, [organizer_email], fail_silently=True)
