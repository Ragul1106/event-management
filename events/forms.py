from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Event

User = get_user_model()


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="Required. Enter a valid email address.")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

class EventModelForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ["title", "date", "description", "image"]

        widgets = {
            "date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

class EventSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Search")
    when = forms.ChoiceField(
        required=False,
        choices=[("", "All"), ("upcoming", "Upcoming"), ("past", "Past")],
        label="When"
    )

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
