import os
import json
import django
from datetime import datetime
from django.utils import timezone  # Для исправления RuntimeWarning с таймзонами

# 1. Настройка окружения Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medcore.settings')
django.setup()

# Импортируем модели после инициализации Django
from django.contrib.auth.models import User
from clinic.models import Patient, Doctor, Appointment

def load_my_data():
    file_path = 'data.json'
    
    if not os.path.exists(file_path):
        print(f"❌ Ошибка: Файл {file_path} не найден!")
        return

    print("📖 Читаем data.json...")
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("🚀 Начинаем импорт данных в базу...")

    # --- 1. ИМПОРТ ПАЦИЕНТОВ ---
    print("👤 Импортируем пациентов...")
    for p_data in data.get('patients', []):
        iin = p_data.get('iin')
        
        try:
            year_part = int(iin[0:2])
            month_part = int(iin[2:4])
            day_part = int(iin[4:6])
            
            if year_part > 30:
                full_year = 1900 + year_part
            else:
                full_year = 2000 + year_part
                
            dob_value = datetime(year=full_year, month=month_part, day=day_part).date()
        except Exception:
            dob_value = datetime(1990, 1, 1).date()

        Patient.objects.get_or_create(
            iin=iin,
            defaults={
                'full_name': p_data.get('full_name'),
                'phone': p_data.get('phone'),
                'dob': dob_value
            }
        )

    # --- 2. ИМПОРТ ВРАЧЕЙ ---
    print("👨‍⚕️ Импортируем врачей...")
    for d_data in data.get('doctors', []):
        user, created = User.objects.get_or_create(
            username=d_data.get('username'),
            defaults={
                'first_name': d_data.get('first_name'),
                'last_name': d_data.get('last_name'),
            }
        )
        if created:
            user.set_password(d_data.get('password'))
            user.save()

        Doctor.objects.get_or_create(
            user=user,
            defaults={
                'specialty': d_data.get('specialty')
            }
        )

    # Маппинг статусов (переводим на русский для твоих графиков)
    status_mapping = {
        'completed': 'Завершен',
        'pending': 'Ожидает',
        'canceled': 'Отменен',
    }

    # --- 3. ИМПОРТ ПРИЕМОВ ---
    print("📅 Импортируем приемы...")
    for a_data in data.get('appointments', []):
        try:
            patient = Patient.objects.get(iin=a_data.get('patient_iin'))
            doctor = Doctor.objects.get(user__username=a_data.get('doctor_username'))
            
            # Парсим дату и делаем её aware (с учетом таймзоны проекта)
            dt_str = a_data.get('date_time')
            if dt_str.endswith('Z'):
                dt_str = dt_str[:-1]
            naive_dt = datetime.fromisoformat(dt_str)
            # Делаем дату понятной для Django с включенным USE_TZ
            aware_dt = timezone.make_aware(naive_dt, timezone.get_current_timezone())

            # Переводим статус
            json_status = a_data.get('status', 'pending')
            db_status = status_mapping.get(json_status, json_status)

            # Создаем запись приема БЕЗ поля notes, так как его нет в модели
            Appointment.objects.get_or_create(
                patient=patient,
                doctor=doctor,
                date_time=aware_dt,
                defaults={
                    'status': db_status
                }
            )
        except Patient.DoesNotExist:
            print(f"⚠️ Пропущено: Пациент с ИИН {a_data.get('patient_iin')} не найден в базе.")
        except Doctor.DoesNotExist:
            print(f"⚠️ Пропущено: Врач {a_data.get('doctor_username')} не найден в базе.")
        except Exception as e:
            print(f"⚠️ Ошибка при импорте приема: {e}")

    print("🎉 Все данные успешно импортированы!")

if __name__ == '__main__':
    load_my_data()