from django.db import models
from django.contrib.auth.models import User


class Patient(models.Model):
    iin = models.CharField(max_length=12, unique=True, verbose_name="ИИН")
    full_name = models.CharField(max_length=255, verbose_name="ФИО")
    dob = models.DateField(verbose_name="Дата рождения", blank=True, null=True)
    phone = models.CharField(max_length=20, verbose_name="Телефон")

    class Meta:
        verbose_name = "Пациент"
        verbose_name_plural = "Пациенты"

    def __str__(self):
        return self.full_name


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    full_name = models.CharField(max_length=255, verbose_name="ФИО врача")
    specialty = models.CharField(max_length=100, verbose_name="Специальность")

    class Meta:
        verbose_name = "Врач"
        verbose_name_plural = "Врачи"

    def __str__(self):
        return self.full_name


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Ожидает', 'Ожидает'),
        ('Завершен', 'Завершен'),
        ('Отменен', 'Отменен'),
    ]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name="Пациент")
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name="Врач")
    date_time = models.DateTimeField(verbose_name="Дата и время приёма")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Ожидает', verbose_name="Статус")

    class Meta:
        verbose_name = "Приём"
        verbose_name_plural = "Приёмы"

    def __str__(self):
        return f"{self.patient} → {self.doctor} [{self.date_time:%d.%m.%Y %H:%M}]"