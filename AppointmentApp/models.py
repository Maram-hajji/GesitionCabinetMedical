from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Status(models.TextChoices):
    PENDING = "PENDING", "En attente"
    CONFIRMED = "CONFIRMED", "Confirmé"
    CANCELLED = "CANCELLED", "Annulé"


class Appointment(models.Model):
    reason = models.TextField()
    prescription = models.FileField(
        upload_to="prescriptions/",
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=["pdf"])],
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    duration_minutes = models.PositiveIntegerField(default=30)
    appointment_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    doctor = models.ForeignKey("AccountApp.Doctor", on_delete=models.CASCADE)
    patient = models.ForeignKey("AccountApp.Patient", on_delete=models.CASCADE)

    class Meta:
        ordering = ["appointment_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date"],
                name="unique_doctor_appointment_date",
                violation_error_message="Ce médecin a déjà un rendez-vous à cette date.",
            )
        ]

    def clean(self):
        # La date doit être dans le futur, mais seulement à la création
        # ou quand on la modifie : un rendez-vous passé reste modifiable.
        if not self.appointment_date:
            return
        old = Appointment.objects.filter(pk=self.pk).first()
        unchanged = old and old.appointment_date == self.appointment_date
        if not unchanged and self.appointment_date <= timezone.now():
            raise ValidationError(
                {"appointment_date": "La date doit être postérieure à maintenant."}
            )

    def __str__(self):
        if not self.pk:
            return "Nouveau rendez-vous"
        date = timezone.localtime(self.appointment_date).strftime("%d/%m/%Y %H:%M")
        return f"{self.patient} - {self.doctor} - {date}"