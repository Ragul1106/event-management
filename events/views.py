from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Event, Registration
from .forms import EventModelForm, EventSearchForm, UserRegistrationForm
from django.contrib.auth import login

def register_user(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # automatically log them in
            messages.success(request, "Thanks for registering — you are now logged in.")
            # respect next parameter if present
            next_url = request.GET.get("next") or request.POST.get("next") or "events:list"
            return redirect(next_url)
    else:
        form = UserRegistrationForm()
    return render(request, "events/registration/register.html", {"form": form})

class EventListView(ListView):
    model = Event
    template_name = "events/event_list.html"
    context_object_name = "events"
    paginate_by = 3

    def get_queryset(self):
        qs = Event.objects.select_related("organizer").all()
        form = EventSearchForm(self.request.GET)
        if form.is_valid():
            q = form.cleaned_data.get("q")
            when = form.cleaned_data.get("when")
            if q:
                qs = qs.filter(title__icontains=q)
            now = timezone.now()
            if when == "upcoming":
                qs = qs.filter(date__gte=now)
            elif when == "past":
                qs = qs.filter(date__lt=now)
        # ordering already declared in model but ensure stable order
        return qs.order_by("date")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_form"] = EventSearchForm(self.request.GET)
        return ctx


class EventDetailView(DetailView):
    model = Event
    template_name = "events/event_detail.html"
    context_object_name = "event"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        event = self.object
        ctx["is_registered"] = False
        if user.is_authenticated:
            ctx["is_registered"] = Registration.objects.filter(event=event, user=user, status=Registration.STATUS_REGISTERED).exists()
        return ctx


class EventCreateView(LoginRequiredMixin, CreateView):
    model = Event
    form_class = EventModelForm
    template_name = "events/event_form.html"

    def form_valid(self, form):
        form.instance.organizer = self.request.user
        return super().form_valid(form)


class EventUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Event
    form_class = EventModelForm
    template_name = "events/event_form.html"

    def test_func(self):
        event = self.get_object()
        return event.organizer == self.request.user


class EventDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Event
    template_name = "events/event_confirm_delete.html"
    success_url = reverse_lazy("events:list")

    def test_func(self):
        event = self.get_object()
        return event.organizer == self.request.user


@login_required
def toggle_registration(request, pk):
    event = get_object_or_404(Event, pk=pk)
    user = request.user
    reg, created = Registration.objects.get_or_create(event=event, user=user)
    if not created and reg.status == Registration.STATUS_REGISTERED:
        reg.status = Registration.STATUS_CANCELLED
        reg.save()
        messages.success(request, "You have unregistered from the event.")
    else:
        reg.status = Registration.STATUS_REGISTERED
        reg.save()
        messages.success(request, "You have successfully registered for the event.")
    return redirect(event.get_absolute_url())



