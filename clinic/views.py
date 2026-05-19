import json
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Count
from .models import Appointment, Patient, Doctor


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def dashboard(request):
    doctors_data = Appointment.objects.values('doctor__full_name').annotate(count=Count('id'))
    doc_labels = [d['doctor__full_name'] or 'Не указан' for d in doctors_data]
    doc_counts = [d['count'] for d in doctors_data]

    status_data = Appointment.objects.values('status').annotate(count=Count('id'))
    status_labels = [s['status'] for s in status_data]
    status_counts = [s['count'] for s in status_data]

    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    pending = Appointment.objects.filter(status='Ожидает').count()

    return render(request, 'dashboard.html', {
        'doc_labels_json': json.dumps(doc_labels, ensure_ascii=False),
        'doc_counts_json': json.dumps(doc_counts),
        'status_labels_json': json.dumps(status_labels, ensure_ascii=False),
        'status_counts_json': json.dumps(status_counts),
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'pending': pending,
    })


@login_required(login_url='login')
def appointment_list(request):
    query = request.GET.get('search', '')

    if query:
        appointments = Appointment.objects.filter(
            patient__iin__icontains=query
        ).order_by('-date_time')
    else:
        appointments = Appointment.objects.all().order_by('-date_time')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        data = [{
            'patient': appt.patient.full_name,
            'iin': appt.patient.iin,
            'doctor': appt.doctor.full_name if appt.doctor else 'Без врача',
            'date_time': appt.date_time.strftime('%d.%m.%Y %H:%M'),
            'status': appt.status,
        } for appt in appointments[:50]]
        return JsonResponse({'data': data})

    paginator = Paginator(appointments, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'appointment_list.html', {'page_obj': page_obj, 'query': query})