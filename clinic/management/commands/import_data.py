import json
import os
from datetime import datetime
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from clinic.models import Patient, Doctor, Appointment
from django.utils.dateparse import parse_datetime

class Command(BaseCommand):
    help = 'Импортирует тестовые данные из JSON файла'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Путь к JSON файлу')

    def handle(self, *args, **kwargs):
        json_file = kwargs['json_file']

        if not os.path.exists(json_file):
            self.stdout.write(self.style.ERROR(f'Файл {json_file} не найден!'))
            return

        with open(json_file, 'r', encoding='utf-8') as file:
            data = json.load(file)

        for p_data in data.get('patients', []):
            iin = p_data['iin']
            try:
                year_short = int(iin[0:2])
                month = int(iin[2:4])
                day = int(iin[4:6])
                century = 2000 if iin[6] in ['5', '6'] else 1900
                year = century + year_short
                dob = datetime(year, month, day).date()
            except (ValueError, IndexError):
                dob = datetime(1900, 1, 1).date()

            Patient.objects.get_or_create(
                iin=iin,
                defaults={
                    'full_name': p_data['full_name'], 
                    'phone': p_data['phone'], 
                    'dob': dob
                }
            )

        for d_data in data.get('doctors', []):
            user, created = User.objects.get_or_create(
                username=d_data['username'],
                defaults={
                    'first_name': d_data['first_name'],
                    'last_name': d_data['last_name']
                }
            )
            if created:
                user.set_password(d_data['password'])
                user.save()
                
            Doctor.objects.get_or_create(
                user=user, 
                defaults={'specialty': d_data['specialty']}
            )

        for a_data in data.get('appointments', []):
            try:
                patient = Patient.objects.get(iin=a_data['patient_iin'])
                doctor = Doctor.objects.get(user__username=a_data['doctor_username'])
                
                Appointment.objects.get_or_create(
                    patient=patient, 
                    doctor=doctor, 
                    date_time=parse_datetime(a_data['date_time']),
                    defaults={
                        'status': a_data['status'], 
                        'notes': a_data['notes']
                    }
                )
            except Exception as e:
                self.stdout.write(self.style.WARNING(f"Ошибка привязки приема: {e}"))

        self.stdout.write(self.style.SUCCESS('Импорт успешно завершен!'))