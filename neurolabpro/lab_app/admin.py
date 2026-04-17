# from django.contrib import admin

# # Register your models here.
# admin.site.site_header = "NeurolabPro Admin"
# admin.site.site_title = "NeurolabPro Admin Portal"
# admin.site.index_title = "Welcome to NeurolabPro Admin Portal"
# from .models import User

# class userAdmin(admin.ModelAdmin):
#     list_display = ('email', 'role', 'is_staff', 'is_active')
#     list_filter = ('role', 'is_staff', 'is_active')
#     search_fields = ('email',)
#     ordering = ('email',)
#     fieldsets = (
#         (None, {'fields': ('email', 'password')}),
#         ('Personal info', {'fields': ('first_name', 'last_name', 'phone', 'role')}),
#         ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
#         ('Important dates', {'fields': ('last_login', 'date_joined')}),
#     )
    
# admin.site.register(User, userAdmin)


# class hospitalAdmin(admin.ModelAdmin):
#     list_display = ()
from django.contrib import admin
from .models import (
    User, Hospital, Doctor, Patient, Lab, 
    LabManager, LabTechnician, TestType, 
    TestOrder, TestResult, TestSchedule
)

# Admin site configuration
admin.site.site_header = "NeurolabPro Admin"
admin.site.site_title = "NeurolabPro Admin Portal"
admin.site.index_title = "Welcome to NeurolabPro Admin Portal"


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('email', 'first_name', 'last_name', 'role', 'phone', 'is_staff', 'is_active','password')
    list_filter = ('role', 'is_staff', 'is_active', 'created_at')
    search_fields = ('email', 'first_name', 'last_name', 'phone')
    ordering = ('email',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'phone', 'role')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'address')
    search_fields = ('name', 'address')
    list_filter = ('name',)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'specialization', 'license_number', 'hospital')
    list_filter = ('specialization', 'hospital')
    search_fields = ('user__first_name', 'user__last_name', 'specialization', 'license_number')
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Doctor Name'


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'date_of_birth', 'gender', 'blood_group')
    list_filter = ('gender', 'blood_group')
    search_fields = ('user__first_name', 'user__last_name', 'blood_group')
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Patient Name'


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ('name', 'address')
    search_fields = ('name', 'address')


@admin.register(LabManager)
class LabManagerAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'lab')
    list_filter = ('lab',)
    search_fields = ('user__first_name', 'user__last_name', 'lab__name')
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Manager Name'


@admin.register(LabTechnician)
class LabTechnicianAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'lab', 'specialization', 'years_experience')
    list_filter = ('lab', 'specialization')
    search_fields = ('user__first_name', 'user__last_name', 'lab__name', 'specialization')
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Technician Name'


@admin.register(TestType)
class TestTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'price')
    list_filter = ('price',)
    search_fields = ('name', 'description')


@admin.register(TestOrder)
class TestOrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'test_type', 'lab', 'order_date', 'status', 'created_by')
    list_filter = ('status', 'order_date', 'lab', 'created_by')
    search_fields = ('patient__user__first_name', 'patient__user__last_name', 'test_type__name')
    date_hierarchy = 'order_date'


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ('test_order', 'status', 'uploaded_by', 'verified_by', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('test_order__id', 'uploaded_by__user__first_name', 'verified_by__user__first_name')
    date_hierarchy = 'created_at'


@admin.register(TestSchedule)
class TestScheduleAdmin(admin.ModelAdmin):
    list_display = ('test_order', 'scheduled_date', 'scheduled_time', 'status', 'lab_manager', 'lab_technician')
    list_filter = ('status', 'scheduled_date', 'lab_manager', 'lab_technician')
    search_fields = ('test_order__id', 'lab_manager__user__first_name', 'lab_technician__user__first_name')