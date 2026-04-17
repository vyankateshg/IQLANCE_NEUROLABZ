from django.db import models
# from django.contrib.auth.models import AbstractUser
# from django.utils import timezone
from django.contrib.auth.models import AbstractUser
# from django.db import models
from .manager import CustomUserManager
# # from .manager import CustomUserManager  #
# # Create your models here.


class User(AbstractUser):
    """
    Custom User model with email as the primary authentication field.
    """
    
    # Remove username field requirement
    username = None  # We don't need username anymore
    
    # Make email unique and required
    email = models.EmailField(
        verbose_name='email address',
        max_length=255,
        unique=True,
        error_messages={
            'unique': 'A user with this email already exists.',
        }
    )
    

    ROLE_CHOICES = [
        ("SystemAdmin", "System Admin"),
        ("Doctor", "Doctor"),
        ("Patient", "Patient"),
        ("LabManager", "Lab Manager"),
        ("LabTechnician", "Lab Technician"),
    ]
    
    phone = models.CharField(max_length=15, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="Patient")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Use email as the authentication field
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    # Fields required when creating superuser

    objects = CustomUserManager()
    # for user creation and management


class Hospital(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    
 

    def __str__(self):
        return self.name


class Doctor(models.Model):
    user = models.OneToOneField("User", on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100)
    license_number = models.CharField(max_length=50)
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name()}"


class Patient(models.Model):
    user = models.OneToOneField("User", on_delete=models.CASCADE)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    blood_group = models.CharField(max_length=5, blank=True, null=True)
    emergency_contact = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.user.get_full_name()


class Lab(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    # is_hospital_lab = models.BooleanField(default=False)
    # hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.name


class LabManager(models.Model):
    user = models.OneToOneField("User", on_delete=models.CASCADE)
    lab = models.ForeignKey(Lab, on_delete=models.CASCADE)
    # can_create_orders = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.lab.name}"


class LabTechnician(models.Model):
    user = models.OneToOneField("User", on_delete=models.CASCADE)
    lab = models.ForeignKey(Lab, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    years_experience = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.lab.name}"


class TestType(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.name


class TestOrder(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True)
    lab = models.ForeignKey(Lab, on_delete=models.CASCADE)
    test_type = models.ForeignKey(TestType, on_delete=models.CASCADE)
    order_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[("Pending", "Pending"), ("Completed", "Completed")],
        default="Pending"
    )
    created_by = models.CharField(
        max_length=20,
        choices=[("Patient", "Patient"), ("Doctor", "Doctor"), ("LabManager", "LabManager")]
    )

    def __str__(self):
        return f"Order {self.id} - {self.test_type.name}"


# class TestResult(models.Model):
#     test_order = models.OneToOneField(TestOrder, on_delete=models.CASCADE)
#     raw_data = models.TextField(blank=True, null=True)
#     final_report = models.FileField(("Final Report"), upload_to=None, max_length=100, blank=True, null=True)
#     uploaded_by = models.ForeignKey(LabTechnician, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_results")
#     verified_by = models.ForeignKey(LabManager, on_delete=models.SET_NULL, null=True, blank=True, related_name="verified_results")
#     status = models.CharField(
#         max_length=20,
#         choices=[("Pending", "Pending"), ("Under Review", "Under Review"), ("Finalized", "Finalized")],
#         default="Pending"
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
#     verified_at = models.DateTimeField(blank=True, null=True)

#     def __str__(self):
#         return f"Result for Order {self.test_order.id}"

class TestResult(models.Model):
    test_order = models.OneToOneField(TestOrder, on_delete=models.CASCADE)
    raw_data = models.TextField(blank=True, null=True)
    
    # Store uploaded PDF/Docs in a folder like 'reports/'
    final_report = models.FileField(
        "Final Report",
        upload_to="reports/",
        max_length=255,
        blank=True,
        null=True
    )

    uploaded_by = models.ForeignKey(
        LabTechnician,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_results"
    )
    verified_by = models.ForeignKey(
        LabManager,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_results"
    )

    status = models.CharField(
        max_length=20,
        choices=[("Pending", "Pending"), ("Under Review", "Under Review"), ("Finalized", "Finalized")],
        default="Pending"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    verified_at = models.DateTimeField(blank=True, null=True)
    dr_prescription = models.TextField(null=True, blank=True)
    

    def __str__(self):
        return f"Result for Order {self.test_order.id}"

    
    
class TestSchedule(models.Model):
    test_order = models.OneToOneField(TestOrder, on_delete=models.CASCADE, related_name="schedule")
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    lab_manager = models.ForeignKey(LabManager, on_delete=models.SET_NULL, null=True, blank=True, related_name="scheduled_tests")
    # lab_technician = models.ForeignKey(LabTechnician,on_delete=models.SET_NULL,null=True,blank=True, related_name="tester")
    lab_technician = models.ForeignKey(
    LabTechnician,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="tester"
)

    status = models.CharField(
        max_length=20,
        choices=[("Scheduled", "Scheduled"), ("Cancelled", "Cancelled"), ("Completed", "Completed")],
        default="Scheduled"
    )
    notes = models.TextField(blank=True, null=True)  # special instructions like fasting, bring reports, etc.

    def __str__(self):
        return f"Schedule for Order {self.test_order.id} on {self.scheduled_date} at {self.scheduled_time}"
