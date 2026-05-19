import os
import sys
import django
import random
from datetime import date, datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medcore.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from clinic.models import Patient, Doctor, Appointment

# Суперпользователь
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@medcore.kz', 'admin123')
    print("✓ Суперпользователь: admin / admin123")
else:
    print("• Суперпользователь уже существует")

# Врачи
doctors_data = [
    ('Асанов Берик Маратович', 'Терапевт', 'berik'),
    ('Бекова Айгуль Сериковна', 'Кардиолог', 'aigul'),
    ('Джаксыбеков Данияр', 'Хирург', 'daniyar'),
    ('Нурланова Зарина Бакытовна', 'Педиатр', 'zarina'),
    ('Сейткали Руслан Асылович', 'Невролог', 'ruslan'),
    ('Ахметова Гульмира', 'Эндокринолог', 'gulmira'),
]

doctors = []
for full_name, specialty, username in doctors_data:
    user, _ = User.objects.get_or_create(username=username, defaults={
        'first_name': full_name.split()[1] if len(full_name.split()) > 1 else '',
        'last_name': full_name.split()[0],
    })
    user.set_password('doctor123')
    user.save()
    doc, _ = Doctor.objects.get_or_create(user=user, defaults={
        'full_name': full_name,
        'specialty': specialty,
    })
    doctors.append(doc)
print(f"✓ Врачей: {len(doctors)}")

# Пациенты
patients_data = [
    ('Смагулов Алихан Берикович', '980412345678', '1998-04-12', '+7 701 234 56 78'),
    ('Жумабаева Дина Ерланқызы', '950823456789', '1995-08-23', '+7 702 345 67 89'),
    ('Бейсенов Нурлан Сейтқалиұлы', '870304567890', '1987-03-04', '+7 703 456 78 90'),
    ('Касымова Айнур Мейрамқызы', '010915678901', '2001-09-15', '+7 705 567 89 01'),
    ('Тулеуов Ерлан Жаксылықович', '920601789012', '1992-06-01', '+7 707 678 90 12'),
    ('Рысбекова Гульнара Асқарқызы', '830717890123', '1983-07-17', '+7 708 789 01 23'),
    ('Муратов Асхат Болатбекович', '760220901234', '1976-02-20', '+7 701 890 12 34'),
    ('Абдрахманова Мадина', '031128012345', '2003-11-28', '+7 702 901 23 45'),
    ('Кенжебаев Дастан Сабырович', '991005123456', '1999-10-05', '+7 705 012 34 56'),
    ('Сатыбалдиева Жанар Нурланқызы', '880312234567', '1988-03-12', '+7 707 123 45 67'),
    ('Оспанов Бауыржан Еркінұлы', '940527345678', '1994-05-27', '+7 708 234 56 78'),
    ('Дюсенова Камила Айбекқызы', '050804456789', '2005-08-04', '+7 701 345 67 89'),
]

patients = []
for full_name, iin, dob, phone in patients_data:
    p, _ = Patient.objects.get_or_create(iin=iin, defaults={
        'full_name': full_name,
        'dob': date.fromisoformat(dob),
        'phone': phone,
    })
    patients.append(p)
print(f"✓ Пациентов: {len(patients)}")

# Приёмы
statuses = ['Ожидает', 'Ожидает', 'Завершен', 'Завершен', 'Завершен', 'Отменен']
now = datetime.now()
count = 0

for i in range(60):
    patient = random.choice(patients)
    doctor = random.choice(doctors)
    days_offset = random.randint(-60, 14)
    hour = random.randint(8, 17)
    minute = random.choice([0, 15, 30, 45])
    dt = now.replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=days_offset)

    status = 'Ожидает' if days_offset > 0 else random.choice(statuses)

    Appointment.objects.create(
        patient=patient,
        doctor=doctor,
        date_time=dt,
        status=status,
    )
    count += 1

print(f"✓ Приёмов создано: {count}")
print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print("  Логин:  admin")
print("  Пароль: admin123")
print("  URL:    http://127.0.0.1:8000/admin/")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")