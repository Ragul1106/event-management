from django.contrib import admin
from .models import Event, Registration




@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "date", "organizer")
    list_filter = ("date", "organizer")
    search_fields = ("title", "organizer__username", "organizer__email")
    date_hierarchy = "date"
    ordering = ("-date",)


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("event", "user", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("event__title", "user__username", "user__email")
