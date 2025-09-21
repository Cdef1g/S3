from django.db import models
from django.utils import timezone

class Hospital(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()

    def __str__(self):
        return self.name


class Doctor(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    specialization = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Patient(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.name


# Combined Appointment model that handles both types of appointments
class Appointment(models.Model):
    APPOINTMENT_TYPES = (
        ('doctor', 'Doctor Appointment'),
        ('general', 'General Inquiry'),
    )
    
    STATUS_CHOICES = [
        ("Pending", "Pending"), 
        ("Confirmed", "Confirmed"), 
        ("Cancelled", "Cancelled")
    ]
    
    # Appointment type to distinguish between doctor appointments and general inquiries
    appointment_type = models.CharField(max_length=10, choices=APPOINTMENT_TYPES, default='general')
    
    # Fields for general inquiries
    name = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=15, default='0000000000')  # Added default value
    email = models.EmailField(blank=True, null=True)
    query = models.TextField(blank=True, null=True)
    
    # Fields for doctor appointments
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, blank=True, null=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, blank=True, null=True)
    date = models.DateTimeField(blank=True, null=True)
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )
    
    created_at = models.DateTimeField(default=timezone.now)  # Added default value

    def __str__(self):
        if self.appointment_type == 'doctor' and self.patient and self.doctor:
            return f"{self.patient.name} → {self.doctor.name} on {self.date.strftime('%Y-%m-%d %H:%M')}"
        else:
            return f"General Appointment: {self.name} - {self.query[:20] if self.query else 'No query'}"