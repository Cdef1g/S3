from django.shortcuts import render, redirect
from .models import Hospital, Doctor, Patient, Appointment
from datetime import datetime
from django.core.mail import send_mail
from django.conf import settings
from django.contrib import messages

from django.contrib.auth.models import User
from django.contrib.auth import login


def home(request):
    hospitals = Hospital.objects.all()
    doctors = Doctor.objects.all()
    
    # Add the two new doctors if they don't exist
    qrg_hospital = Hospital.objects.filter(name__icontains="qrg").first()
    abcd_hospital = Hospital.objects.filter(name__icontains="abcd").first()
    
    if qrg_hospital and not Doctor.objects.filter(name="Puneet").exists():
        Doctor.objects.create(
            name="Puneet",
            specialization="Naali Expert",
            hospital=qrg_hospital
        )
    
    if abcd_hospital and not Doctor.objects.filter(name="Sherpal Bairagi").exists():
        Doctor.objects.create(
            name="Sherpal Bairagi",
            specialization="Acting Expert",
            hospital=abcd_hospital
        )
    
    return render(request, "hospital/home.html", {"hospitals": hospitals, "doctors": doctors})


def book_appointment(request):
    if request.method == "POST":
        # Check which form was submitted
        if 'patient_name' in request.POST:  # First form (with doctor selection)
            patient_name = request.POST.get("patient_name")
            patient_email = request.POST.get("patient_email")
            patient_phone = request.POST.get("patient_phone")
            doctor_id = request.POST.get("doctor")
            date_str = request.POST.get("date")

            # FIXED: Handle MultipleObjectsReturned error
            try:
                # Try to find patient by phone (more unique than name)
                patient = Patient.objects.get(phone=patient_phone)
                # Update patient info if found
                patient.name = patient_name
                patient.email = patient_email
                patient.save()
            except Patient.DoesNotExist:
                # Create new patient if not found
                patient = Patient.objects.create(
                    name=patient_name,
                    email=patient_email,
                    phone=patient_phone
                )
            except Patient.MultipleObjectsReturned:
                # Handle case where multiple patients have same phone
                patient = Patient.objects.filter(phone=patient_phone).first()
                patient.name = patient_name
                patient.email = patient_email
                patient.save()

            # Convert string to datetime safely
            try:
                appointment_date = datetime.fromisoformat(date_str)  # e.g. 2025-09-14T10:30
            except ValueError:
                try:
                    appointment_date = datetime.strptime(date_str, "%Y-%m-%d")  # e.g. 2025-09-14
                except ValueError:
                    appointment_date = datetime.now()

            # Save appointment
            doctor = Doctor.objects.get(id=doctor_id)
            appointment = Appointment.objects.create(
                appointment_type='doctor',
                patient=patient,
                doctor=doctor,
                date=appointment_date,
                phone=patient_phone
            )

            # ✅ Send confirmation email
            subject = "Appointment Confirmation"
            message = f"""
Hello {patient.name},

Your appointment has been successfully booked!

📅 Date: {appointment.date.strftime('%Y-%m-%d %H:%M')}
👨‍⚕️ Doctor: {doctor.name} ({doctor.specialization})
🏥 Hospital: {doctor.hospital.name}

Thank you for using our Hospital Appointment System!
            """
            try:
                send_mail(
                    subject,
                    message,
                    settings.EMAIL_HOST_USER,         # from email
                    [patient.email],                  # to email
                    fail_silently=False,
                )
                # SUCCESS MESSAGE with green color
                messages.success(request, f"✅ Appointment booked successfully for {patient.name}. A confirmation email has been sent to {patient.email}.")
            except Exception as e:
                # SUCCESS MESSAGE with green color (even if email fails)
                messages.success(request, f"✅ Appointment booked for {patient.name}. (Email could not be sent: {str(e)})")
            
            return redirect('home')
        
        else:  # Second form (simple contact form)
            name = request.POST.get("name")
            phone = request.POST.get("phone")
            email = request.POST.get("email")
            query = request.POST.get("query")

            Appointment.objects.create(
                appointment_type='general',
                name=name,
                phone=phone,
                email=email,
                query=query
            )
            
            # SUCCESS MESSAGE with green color
            messages.success(request, '🎉 Your appointment request has been submitted successfully! We will contact you soon.')
            return redirect("home")  # Go back to homepage after submit

    # If it's a GET request, render the form
    doctors = Doctor.objects.all()
    return render(request, "hospital/book_appointment.html", {"doctors": doctors})


# 👇 New Signup View
def signup_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]

        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        # SUCCESS MESSAGE with green color
        messages.success(request, '🎉 Your account has been created successfully! Welcome to our Hospital App.')
        return redirect("home")

    return render(request, "registration/signup.html")


# 👇 Appointment Page View (added)
def appointment_view(request):
    appointments = Appointment.objects.all().order_by("-date")
    return render(request, "hospital/appointment.html", {"appointments": appointments})
