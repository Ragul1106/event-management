from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

User = get_user_model()



class Event(models.Model):
    title = models.CharField(max_length=255)
    date = models.DateTimeField()
    organizer = models.ForeignKey(User, related_name="organized_events", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="event_posters/", null=True, blank=True)
    description = models.TextField(blank=True)
    attendees = models.ManyToManyField(User, through="Registration", related_name="events_attending")

    class Meta:
        ordering = ["date"]
    
    def registered_count(self):
        return self.registrations.filter(status=Registration.STATUS_REGISTERED).count()

    def __str__(self):
        return f"{self.title} — {self.date.strftime('%Y-%m-%d %H:%M')}"

    def get_absolute_url(self):
        return reverse("events:detail", kwargs={"pk": self.pk})

    @property
    def is_upcoming(self):
        return self.date >= timezone.now()
    
    @property
    def registered_count_prop(self):
        return self.registrations.filter(status=Registration.STATUS_REGISTERED).count()


class Registration(models.Model):
    STATUS_REGISTERED = "registered"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_REGISTERED, "Registered"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="registrations")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_REGISTERED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "user")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} -> {self.event} ({self.status})"
