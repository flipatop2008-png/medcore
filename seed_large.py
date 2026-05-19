"""
MedCore — генерация тестовых данных через Faker
Создаёт: 200 пациентов, 20 врачей, 1500 приёмов
"""
import os
import sys
import django
import random
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medcore.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from faker import Faker
from django.contrib.auth.models import User
from django.utils import timezone
from clinic.models import Patient, Doctor, Appointment

fake = Faker('ru_RU')
random.seed(42)

# ── Специальности ──────────────────────────────────────────
SPECIALTIES = [
    'Терапевт', 'Кардиолог', 'Хирург', 'Педиатр', 'Невролог',
    'Эндокринолог', 'Офтальмолог', 'Дерматолог', 'Ортопед',
    'Гастроэнтеролог', 'Пульмонолог', 'Уролог', 'Гинеколог',
    'Психиатр', 'Онколог', 'Ревматолог', 'Нефролог', 'Гематолог',
    'Инфекционист', 'Аллерголог',
]

STATUSES = ['Ожидает', 'Завершен', 'Завершен', 'Завершен', 'Отменен']


def generate_iin():
    """Генерация уникального 12-значного ИИН."""
    while True:
        dob = fake.date_of_birth(minimum_age=1, maximum_age=90)
        yy = str(dob.year)[2:]
        mm = str(dob.month).zfill(2)
        dd = str(dob.day).zfill(2)
        gender_century = random.choice(['1', '2', '3', '4'])
        tail = ''.join([str(random.randint(0, 9)) for _ in range(5)])
        iin = f"{yy}{mm}{dd}{gender_century}{tail}"
        if not Patient.objects.filter(iin=iin).exists():
            return iin, dob


# ── 1. Врачи (20) ──────────────────────────────────────────
print("👨‍⚕️  Создаём врачей...")
doctors = list(Doctor.objects.all())
existing_count = len(doctors)
needed = 20 - existing_count

for i in range(needed):
    first  = fake.first_name()
    last   = fake.last_name()
    middle = fake.middle_name()
    full_name = f"{last} {first} {middle}"
    username = f"doc_{fake.unique.bothify('????##')}"

    user = User.objects.create_user(
        username=username,
        password='doctor123',
        first_name=first,
        last_name=last,
    )
    doc = Doctor.objects.create(
        user=user,
        full_name=full_name,
        specialty=SPECIALTIES[i % len(SPECIALTIES)],
    )
    doctors.append(doc)

print(f"   ✓ Врачей всего: {len(doctors)}")


# ── 2. Пациенты (200) ──────────────────────────────────────
print("🧑  Создаём пациентов...")
patients = list(Patient.objects.all())
needed = 200 - len(patients)

batch = []
for _ in range(needed):
    iin, dob = generate_iin()
    first  = fake.first_name()
    last   = fake.last_name()
    middle = fake.middle_name()
    batch.append(Patient(
        iin=iin,
        full_name=f"{last} {first} {middle}",
        dob=dob,
        phone=fake.phone_number(),
    ))

Patient.objects.bulk_create(batch)
patients = list(Patient.objects.all())
print(f"   ✓ Пациентов всего: {len(patients)}")


# ── 3. Приёмы (1500) ───────────────────────────────────────
print("📅  Создаём приёмы...")

existing_appts = Appointment.objects.count()
needed = 1500 - existing_appts
now = timezone.now()

batch = []
for _ in range(needed):
    days_offset = random.randint(-180, 60)
    hour  = random.randint(8, 17)
    minute = random.choice([0, 15, 30, 45])
    dt = now.replace(hour=hour, minute=minute, second=0, microsecond=0) \
         + timedelta(days=days_offset)

    if days_offset > 0:
        status = 'Ожидает'
    else:
        status = random.choice(STATUSES)

    batch.append(Appointment(
        patient=random.choice(patients),
        doctor=random.choice(doctors),
        date_time=dt,
        status=status,
    ))

    if len(batch) >= 500:
        Appointment.objects.bulk_create(batch)
        batch = []

if batch:
    Appointment.objects.bulk_create(batch)

total_appts = Appointment.objects.count()
print(f"   ✓ Приёмов всего: {total_appts}")


# ── Итог ───────────────────────────────────────────────────
from django.db.models import Count
print()
print("━" * 42)
print(f"  👥  Пациентов : {Patient.objects.count()}")
print(f"  👨‍⚕️   Врачей    : {Doctor.objects.count()}")
print(f"  📅  Приёмов   : {Appointment.objects.count()}")
print()

by_status = Appointment.objects.values('status').annotate(n=Count('id'))
for row in by_status:
    bar = '█' * (row['n'] // 30)
    print(f"  {row['status']:10} {row['n']:5}  {bar}")

print("━" * 42)
print("  Готово! Запускай сервер и проверяй.")
print("━" * 42)