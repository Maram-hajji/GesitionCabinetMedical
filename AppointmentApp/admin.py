from datetime import timedelta

from django.contrib import admin, messages
from django.utils import timezone

from .models import Appointment, Status


# ---------------------------------------------------------------- Question 3.5
class AppointmentInline(admin.StackedInline):
    """Historique des rendez-vous, affiché dans la fiche du patient."""

    model = Appointment
    fk_name = "patient"
    extra = 0


# ---------------------------------------------------------------- Question 4.3
class DateRangeFilter(admin.SimpleListFilter):
    title = "date du rendez-vous"
    parameter_name = "date_range"

    def lookups(self, request, model_admin):
        return (
            ("today", "Aujourd'hui"),
            ("week", "Cette semaine"),
            ("upcoming", "À venir"),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == "today":
            return queryset.filter(appointment_date__date=today)
        if self.value() == "week":
            monday = today - timedelta(days=today.weekday())
            sunday = monday + timedelta(days=6)
            return queryset.filter(appointment_date__date__range=(monday, sunday))
        if self.value() == "upcoming":
            return queryset.filter(appointment_date__gt=timezone.now())
        return queryset


# ---------------------------------------------------------------- Question 4.8
@admin.action(description="Confirmer les rendez-vous sélectionnés")
def confirm_appointments(modeladmin, request, queryset):
    count = queryset.update(status=Status.CONFIRMED)
    modeladmin.message_user(
        request, f"{count} rendez-vous confirmé(s).", messages.SUCCESS
    )


@admin.action(description="Annuler les rendez-vous sélectionnés")
def cancel_appointments(modeladmin, request, queryset):
    count = queryset.update(status=Status.CANCELLED)
    modeladmin.message_user(
        request, f"{count} rendez-vous annulé(s).", messages.SUCCESS
    )


# ------------------------------------------------------- Questions 4.2 à 4.8
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    # 4.2
    list_display = (
        "appointment_date",
        "doctor",
        "patient",
        "duration_minutes",
        "status",
    )
    # 4.3
    list_filter = ("status", "doctor", DateRangeFilter)
    # 4.4
    search_fields = (
        "patient__last_name",
        "patient__national_id",
        "doctor__last_name",
        "doctor__license_number",
    )
    # 4.5
    ordering = ("-appointment_date",)
    # 4.6
    readonly_fields = ("created_at", "updated_at")
    # 4.7
    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        (
            "Planification",
            {"fields": ("appointment_date", "duration_minutes", "status")},
        ),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
    # 4.8
    actions = [confirm_appointments, cancel_appointments]