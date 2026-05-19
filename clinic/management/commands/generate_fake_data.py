from django.core.management.base import BaseCommand
from clinic.models import Patient, Doctor, Appointment
from faker import Faker
import random
from django.utils import timezone

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        fake = Faker('ru_RU')
        doctors = [Doctor.objects.create(full_name=fake.name(), specialty="Терапевт") for _ in range(5)]

        for _ in range(1000):
            patient = Patient.objects.create(
                iin=str(fake.random_number(digits=12, fix_len=True)),
                full_name=fake.name(),
                dob=fake.date_of_birth(minimum_age=18, maximum_age=90),
            )
            Appointment.objects.create(
                patient=patient,
                doctor=random.choice(doctors),
                date_time=fake.date_time_this_year(tzinfo=timezone.get_current_timezone()),
                status=random.choice(['Ожидает', 'Завершен', 'Отменен'])
            )
        self.stdout.write(self.style.SUCCESS('1000 записей успешно сгенерировано!'))