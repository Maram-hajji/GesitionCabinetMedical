from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin

from AppointmentApp.admin import AppointmentInline

from .models import Doctor, Patient, Specialty

User = get_user_model()


# ---------------------------------------------------------------- Question 3.1
@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


# ------------------------------------------------------- Questions 3.2 et 3.6
@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "license_number", "phone")
    list_filter = ("specialties",)
    search_fields = ("license_number", "last_name", "first_name")
    ordering = ("last_name",)
    # 3.6 : mêmes sections pour « Ajouter » et « Modifier ».
    # Les champs de User sont hérités : on les cite, on ne les redéclare pas.
    # Pas de mot de passe ici (il serait enregistré en clair).
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Médecin", {"fields": ("license_number", "phone", "specialties")}),
    )


# ---------------------------------------------------- Questions 3.3, 3.5 et 3.6
@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "national_id", "phone", "birth_date")
    search_fields = ("last_name", "first_name", "national_id")
    ordering = ("last_name",)
    inlines = [AppointmentInline]  # 3.5
    fieldsets = (  # 3.6
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )


# ---------------------------------------------------------------- Question 3.4
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # add_fieldsets ne sert que pour le formulaire de création de User.
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Informations personnelles",
            {"classes": ("wide",), "fields": ("first_name", "last_name", "email")},
        ),
    )