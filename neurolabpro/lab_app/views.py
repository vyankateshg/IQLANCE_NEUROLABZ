from time import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
# from .models import User, Hospital, Doctor, Patient, Lab, LabManager, LabTechnician
# from .models import Patient, Lab, TestType, TestOrder, Doctor
from .models import *
from django.utils import timezone

# from pdf 
# def home(request):
#     return render(request, 'home.html')


@transaction.atomic
def register(request):
    hospitals = Hospital.objects.all()
    labs = Lab.objects.all()

    if request.method == 'POST':
        # Collect base form data
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        role = request.POST.get('role')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Validation
        if password != confirm_password:
            messages.error(request, "❌ Passwords do not match")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "⚠️ Email already registered")
            return redirect('register')

        try:
            # Create user
            user = User.objects.create_user(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                phone=phone,
                role=role,
            )
            # user.set_password(password)

            # Role-specific logic
            if role == "Doctor":
                hospital_id = request.POST.get('hospital')
                if hospital_id == "other":  # Add new hospital
                    hospital, _ = Hospital.objects.get_or_create(
                        name=request.POST.get('new_hospital_name'),
                        defaults={'address': request.POST.get('new_hospital_address')}
                    )
                else:
                    hospital = Hospital.objects.get(id=hospital_id) if hospital_id else None

                Doctor.objects.create(
                    user=user,
                    specialization=request.POST.get('specialization'),
                    license_number=request.POST.get('license_number'),
                    hospital=hospital
                )

            elif role == "LabManager":
                lab_id = request.POST.get('lab')
                if lab_id == "other":  # Add new lab
                    lab, _ = Lab.objects.get_or_create(
                        name=request.POST.get('new_lab_name'),
                        defaults={'address': request.POST.get('new_lab_address')}
                    )
                else:
                    lab = Lab.objects.get(id=lab_id) if lab_id else None

                LabManager.objects.create(user=user, lab=lab)

            elif role == "LabTechnician":
                lab_id = request.POST.get('lab')
                lab = Lab.objects.get(id=lab_id) if lab_id else None
                LabTechnician.objects.create(
                    user=user,
                    lab=lab,
                    specialization=request.POST.get('specialization'),
                    years_experience=request.POST.get('years_experience') or None
                )

            elif role == "Patient":
                Patient.objects.create(
                    user=user,
                    date_of_birth=request.POST.get('dob') or None,
                    gender=request.POST.get('gender'),
                    address=request.POST.get('address'),
                    blood_group=request.POST.get('blood_group'),
                    emergency_contact=request.POST.get('emergency_contact')
                )

            messages.success(request, "✅ User registered successfully!")
            return redirect('login')

        except Exception as e:
            messages.error(request, f"⚠️ Something went wrong: {str(e)}")
            return redirect('register')

    return render(request, 'register.html', {"hospitals": hospitals, "labs": labs})


def login_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            user = authenticate(request, email=email, password=password)
            if user is not None:
                auth_login(request, user)
                messages.success(request, "Welcome back! You have logged in successfully ✅")
                if user.role == "LabManager":
                    return redirect('add_lab_technician')
                elif user.role == "Doctor":
                    return redirect('dr_make_test_order')
                elif user.role == "Patient":
                    return redirect('make_test_order')
                elif user.role == "LabTechnician":
                    return redirect('add_test_result')
                else:
                    # return redirect('profile')
                    return redirect('login')
            else:
                messages.error(request, "Invalid email or password ❌")
                return redirect('login')
        except Exception as e:
            messages.error(request, f"Something went wrong: {str(e)}")
            return redirect('login')
        
    return render(request, 'login.html')


def logout_page(request):
    auth_logout(request)
    return redirect('login')


def profile(request):
    user = request.user
    if not user.is_authenticated:
        return redirect('login')
    return render(request, 'profile.html', {"user": user})


@login_required(login_url='/login/')
def patient_dashboard(request):
    """
    Dashboard view for Patient.
    Displays options: View Test Orders, Schedule Tests, Download Reports
    """
    if request.user.role != "Patient":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")

    patient = Patient.objects.get(user=request.user)
    context = {
        "patient": patient
    }

    return render(request, "patients/patient_dashboard.html", context)


@login_required(login_url='/login/')
def lab_manager_dashboard(request):
    """
    Dashboard view for Lab Manager.
    Displays options: Add Lab Technician, Manage Orders, Schedule Tests, Verify Reports, Add Test Types
    """
    if request.user.role != "LabManager":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")

    lab_manager = LabManager.objects.get(user=request.user)
    context = {
        "lab_manager": lab_manager
    }
    return render(request, "lab_manager/lab_dashboard.html", context)


@login_required(login_url='/login/')
def add_lab_technician(request):
    if request.user.role != "LabManager":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")
    """
    Allows Lab Manager to add a new Lab Technician under his lab.
    """
    lab_manager = LabManager.objects.get(user=request.user)

    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        specialization = request.POST.get("specialization")
        experience = request.POST.get("experience")
        password = request.POST.get("password")

        # Create user
        user = User.objects.create_user(
           
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            role="LabTechnician"
        )

        # Attach technician to this manager's lab
        lab_tech = LabTechnician.objects.create(
            user=user,
            lab=lab_manager.lab,
            specialization=specialization,
            years_experience=experience
        )
        if lab_tech.save():
                messages.success(request, "✅ Lab Technician added successfully!")
                return redirect("lab_manager_dashboard")

    return render(request, "lab_manager/add_lab_technician.html")
   

@login_required(login_url='/login/')
def add_test_type(request):
    if request.user.role != "LabManager":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")
    """
    Allows Lab Manager to add new Test Types to his lab.
    """
    lab_manager = LabManager.objects.get(user=request.user)

    if request.method == "POST":
        test_name = request.POST.get("test_name")
        description = request.POST.get("description")
        price = request.POST.get("price")

        # Assuming a TestType model exists
        from .models import TestType
        test_type = TestType.objects.create(
            name=test_name,
            description=description,
            price=price
        )
        
        # Since .create() already saves, just check if it has an ID
        # if test_type.id:
        #     messages.success(request, "✅ Test Type added successfully!")
        # else:
        #     messages.error(request, "❌ Failed to add Test Type.")

        # return redirect("lab_manager_dashboard")
        if test_type.id:
            messages.success(request, "✅ Test Type added successfully!")
        else:
            messages.error(request, "❌ Failed to add Test Type.")

        return render(request, "lab_manager/add_test_type.html")

        


    return render(request, "lab_manager/add_test_type.html")

@login_required(login_url='/login/')
def make_test_order(request):
    user = request.user
    if not user.is_authenticated or user.role != "Patient":
        messages.error(request, "You are not authorized to view this page.")  
        return redirect('login')

    patient = Patient.objects.get(user=user)

    if request.method == 'POST':
        test_type_id = request.POST.get('test_type')
        lab_id = request.POST.get('lab')

        from .models import TestType, Lab, TestOrder
        test_type = TestType.objects.get(id=test_type_id)
        lab = Lab.objects.get(id=lab_id)

        test_order = TestOrder.objects.create(
            patient=patient,
            doctor=None,  # Assuming patient is placing the order
            lab=lab,
            test_type=test_type,
            created_by="Patient"
        )
       
        if test_order.id:
            messages.success(request, "✅ Test order placed successfully!")
        else:
            messages.error(request, "❌ Failed to place Test order.")


    from .models import TestType, Lab
    test_types = TestType.objects.all()
    labs = Lab.objects.all()

    return render(request, 'patients/make_test_order.html', {"test_types": test_types, "labs": labs})


@login_required(login_url='/login/')
def schedule_test(request):
    if request.user.role != "LabManager":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")
    """
    Allows Lab Manager to schedule tests for patients.
    """
    lab_manager = LabManager.objects.get(user=request.user)

    if request.method == "POST":
        test_order_id = request.POST.get("test_order")
        scheduled_date = request.POST.get("scheduled_date")
        scheduled_time = request.POST.get("scheduled_time")
        lab_technician_id = request.POST.get("lab_technician")
        notes = request.POST.get("notes")

        from .models import TestOrder, LabTechnician, TestSchedule
        test_order = TestOrder.objects.get(id=test_order_id)
        lab_technician = LabTechnician.objects.get(id=lab_technician_id)

        test_schedule = TestSchedule.objects.create(
            test_order=test_order,
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            status="Scheduled",
            lab_manager=lab_manager,
            lab_technician=lab_technician,
            notes=notes
        )
        if test_schedule.id:
                messages.success(request, "✅ Test scheduled successfully!")
                return redirect("add_lab_technician")

    from .models import TestOrder, LabTechnician
    test_orders = TestOrder.objects.filter(lab=lab_manager.lab, status="Pending")
    lab_technicians = LabTechnician.objects.filter(lab=lab_manager.lab)

    return render(request, "lab_manager/schedule_test.html", {
        "test_orders": test_orders,
        "lab_technicians": lab_technicians
    })

@login_required(login_url='/login/')
def patient_schedule_test(request):
    user = request.user
    if not user.is_authenticated or user.role != "Patient":
        messages.error(request, "You are not authorized to view this page.")  
        return redirect('login')

    patient = Patient.objects.get(user=user)

    from .models import TestOrder, TestSchedule
    test_orders = TestOrder.objects.filter(patient=patient)
    test_schedules = TestSchedule.objects.filter(test_order__in=test_orders)
    
    return render(request, 'patients/schedule_test.html', {"test_orders": test_orders, "test_schedules": test_schedules})


@login_required(login_url='/login/')
def dr_make_test_order(request):
    user = request.user
    if not user.is_authenticated or user.role != "Doctor":
        messages.error(request, "You are not authorized to view this page.")
        return redirect('login')

    doctor = Doctor.objects.get(user=user)
    patients = Patient.objects.all()
    labs = Lab.objects.all()
    test_types = TestType.objects.all()

    if request.method == 'POST':
        # patient_id = request.POST.get('patient')
        patient_id = request.POST.get("patient_id")
        patient = Patient.objects.get(id=patient_id)

        lab_id = request.POST.get('lab')
        test_type_id = request.POST.get('test_type')

        # patient = Patient.objects.get(id=patient_id)
        lab = Lab.objects.get(id=lab_id)
        test_type = TestType.objects.get(id=test_type_id)

        test_order = TestOrder.objects.create(
            patient=patient,
            doctor=doctor,
            lab=lab,
            test_type=test_type,
            created_by="Doctor"
        )
       
        if test_order.id:
            messages.success(request, "✅ Test order placed successfully!")
        else:
            messages.error(request, "❌ Failed to place Test order.")

    return render(request, "doctors/dr_make_test_order.html", {
        "patients": patients,
        "labs": labs,
        "test_types": test_types
    })






# @login_required(login_url='/login/')
# def add_test_result(request):
#     if request.user.role != "LabTechnician":
#         messages.error(request, "You are not authorized to view this page.")
#         return redirect("login")

#     lab_technician = LabTechnician.objects.get(user=request.user)

#     from .models import TestSchedule, TestResult, TestOrder

#     # 1️⃣ Fetch tests assigned to this technician
#     assigned_tests = TestSchedule.objects.filter(
#         lab_technician=lab_technician,
#         status="Scheduled"
#     )

#     # 2️⃣ If form is submitted for a specific test
#     if request.method == "POST":
#         test_order_id = request.POST.get("test_order_id")
#         raw_data = request.POST.get("raw_data")
#         final_report = request.FILES.get("final_report")

#         try:
#             test_order = TestOrder.objects.get(id=test_order_id, lab=lab_technician.lab)
#         except TestOrder.DoesNotExist:
#             messages.error(request, "❌ Test order not found or unauthorized.")
#             return redirect("lab_technician_dashboard")

#         # Create result
#         test_result = TestResult.objects.create(
#             test_order=test_order,
#             raw_data=raw_data,
#             final_report=final_report,
#             uploaded_by=lab_technician,
#             status="Pending"
#         )

#         if test_result.id:
#             # Update statuses
#             test_order.status = "Completed"
#             test_order.save()

#             schedule = test_order.schedule
#             schedule.status = "Completed"
#             schedule.save()

#             messages.success(request, "✅ Test result submitted successfully!")
#         else:
#             messages.error(request, "❌ Failed to submit result.")

#         return redirect("add_test_result")

#     return render(request, "lab_technicians/add_test_result.html", {
#         "assigned_tests": assigned_tests
#     })
@login_required(login_url='/login/')
def add_test_result(request):
    if request.user.role != "LabTechnician":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")

    lab_technician = LabTechnician.objects.get(user=request.user)
    from .models import TestSchedule, TestResult, TestOrder

    # 1️⃣ Fetch tests assigned to this technician
    assigned_tests = TestSchedule.objects.filter(
        lab_technician=lab_technician,
        status="Scheduled"
    )

    # 2️⃣ Handle form submission
    if request.method == "POST":
        test_order_id = request.POST.get("test_order_id")
        raw_data = request.POST.get("raw_data")
        final_report = request.FILES.get("final_report")  # <-- File upload

        try:
            test_order = TestOrder.objects.get(id=test_order_id, lab=lab_technician.lab)
        except TestOrder.DoesNotExist:
            messages.error(request, "❌ Test order not found or unauthorized.")
            return redirect("lab_technician_dashboard")

        # Prevent duplicate results
        if hasattr(test_order, "testresult"):
            messages.error(request, "⚠️ Result already exists for this test.")
            return redirect("add_test_result")

        # Save result
        test_result = TestResult.objects.create(
            test_order=test_order,
            raw_data=raw_data,
            final_report=final_report,
            uploaded_by=lab_technician,
            status="Pending"
        )

        if test_result.id:
            # Update statuses
            test_order.status = "Completed"
            test_order.save()

            schedule = test_order.schedule
            schedule.status = "Completed"
            schedule.save()

            messages.success(request, "✅ Test result submitted successfully!")
        else:
            messages.error(request, "❌ Failed to submit result.")

        return redirect("add_test_result")

    return render(request, "lab_technicians/add_test_result.html", {
        "assigned_tests": assigned_tests
    })


@login_required(login_url='/login/')
def verify_test_report(request):
    if request.user.role != "LabManager":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")
    """
    Allows Lab Manager to verify and finalize test reports.
    """
    lab_manager = LabManager.objects.get(user=request.user)

    from .models import TestResult
    pending_results = TestResult.objects.filter(
        test_order__lab=lab_manager.lab,
        status="Pending"
    )

    if request.method == "POST":
        result_id = request.POST.get("result_id")
        action = request.POST.get("action")  # 'verify' or 'reject'

        try:
            test_result = TestResult.objects.get(id=result_id, test_order__lab=lab_manager.lab)
        except TestResult.DoesNotExist:
            messages.error(request, "❌ Test result not found or unauthorized.")
            return redirect("lab_manager_dashboard")

        if action == "verify":
            test_result.status = "Finalized"
            test_result.verified_by = lab_manager
            test_result.verified_at = timezone.now()
            test_result.save()
            messages.success(request, "✅ Test result verified and finalized!")
        elif action == "reject":
            test_result.status = "Pending"
            test_result.save()
            messages.info(request, "⚠️ Test result marked as pending for re-evaluation.")
        else:
            messages.error(request, "❌ Invalid action.")

        return redirect("verify_test_report")

    return render(request, "lab_manager/verify_test_report.html", {
        "pending_results": pending_results
    })


# @login_required(login_url='/login/')
# def total_reports(request):
#     if request.user.role != "LabManager":
#         messages.error(request, "You are not authorized to view this page.")
#         return redirect("login")
#     """
#     Displays total reports handled by the lab.
#     """
#     lab_manager = LabManager.objects.get(user=request.user)

#     from .models import TestResult
#     total_results = TestResult.objects.filter(test_order__lab=lab_manager.lab).count()
#     finalized_results = TestResult.objects.filter(test_order__lab=lab_manager.lab, status="Finalized").count()
#     pending_results = TestResult.objects.filter(test_order__lab=lab_manager.lab, status="Pending").count()

#     context = {
#         "total_results": total_results,
#         "finalized_results": finalized_results,
#         "pending_results": pending_results
#     }

#     return render(request, "lab_manager/total_reports.html", context)

# @login_required(login_url='/login/')
# def total_reports(request):
#     if request.user.role != "LabManager":
#         messages.error(request, "You are not authorized to view this page.")
#         return redirect("login")

#     lab_manager = LabManager.objects.get(user=request.user)
#     from .models import TestResult

#     total_results = TestResult.objects.filter(test_order__lab=lab_manager.lab)
#     finalized_results = total_results.filter(status="Finalized")
#     pending_results = total_results.filter(status="Pending")

#     context = {
#         "total_results": total_results,
#         "finalized_results": finalized_results,
#         "pending_results": pending_results
#     }

#     return render(request, "lab_manager/total_reports.html", context)


@login_required(login_url='/login/')
def total_reports(request):
    if request.user.role != "LabManager":
        messages.error(request, "You are not authorized to view this page.")
        return redirect("login")

    lab_manager = LabManager.objects.get(user=request.user)
    from .models import TestResult

    # Querysets
    total_list = TestResult.objects.filter(test_order__lab=lab_manager.lab)
    finalized_list = total_list.filter(status="Finalized")
    pending_list = total_list.filter(status="Pending")

    # Counts
    total_results = total_list.count()
    finalized_results = finalized_list.count()
    pending_results = pending_list.count()

    context = {
        "total_results": total_results,
        "finalized_results": finalized_results,
        "pending_results": pending_results,
        "total_list": total_list,
        "finalized_list": finalized_list,
        "pending_list": pending_list,
    }
    return render(request, "lab_manager/total_reports.html", context)



# @login_required(login_url='/login/')
# def patien_verify_test_report(request):
#     user = request.user
#     if not user.is_authenticated or user.role != "Patient":
#         messages.error(request, "You are not authorized to view this page.")  
#         return redirect('login')

#     patient = Patient.objects.get(user=user)

#     from .models import TestOrder, TestResult
#     test_orders = TestOrder.objects.filter(patient=patient)
#     test_results = TestResult.objects.filter(test_order__in=test_orders, status="Finalized")
    
#     return render(request, 'patients/patient_verify_test_report.html', {"test_orders": test_orders, "test_results": test_results})

@login_required(login_url='/login/')
def patien_verify_test_report(request):
    user = request.user
    if not user.is_authenticated or user.role != "Patient":
        messages.error(request, "You are not authorized to view this page.")  
        return redirect('login')

    patient = Patient.objects.get(user=user)

    from .models import TestOrder, TestResult
    test_orders = TestOrder.objects.filter(patient=patient)
    test_results = TestResult.objects.filter(test_order__in=test_orders, status="Finalized")
    
    return render(
        request,
        'patients/patient_verify_test_report.html',
        {
            "test_orders": test_orders,
            "test_results": test_results
        }
    )




# @login_required(login_url='/login/')
# def dr_verify_test_report(request):
#     user = request.user
#     if not user.is_authenticated or user.role != "Doctor":
#         messages.error(request, "You are not authorized to view this page.")  
#         return redirect('login')

#     doctor = Doctor.objects.get(user=user)

#     from .models import TestOrder, TestResult
#     test_orders = TestOrder.objects.filter(doctor=doctor)
#     test_results = TestResult.objects.filter(test_order__in=test_orders, status="Finalized")
#     if request.method == "POST":
#         result_id = request.POST.get("result_id")

    
#     return render(request, 'doctors/dr_verify_test_report.html', {"test_orders": test_orders, "test_results": test_results})

# @login_required(login_url='/login/')
# def dr_verify_test_report(request):
#     user = request.user
#     if not user.is_authenticated or user.role != "Doctor":
#         messages.error(request, "You are not authorized to view this page.")  
#         return redirect('login')

#     doctor = Doctor.objects.get(user=user)

#     test_orders = TestOrder.objects.filter(doctor=doctor)
#     test_results = TestResult.objects.filter(test_order__in=test_orders, status="Finalized")

#     if request.method == "POST":
#         result_id = request.POST.get("result_id")
#         prescription = request.POST.get("dr_prescription")

#         try:
#             test_result = TestResult.objects.get(id=result_id)
#             test_result.dr_prescription = prescription
#             test_result.save()
#             messages.success(request, "Prescription added successfully!")
#         except TestResult.DoesNotExist:
#             messages.error(request, "Test result not found.")

#         return redirect("dr_verify_test_report")  # refresh after post

#     return render(request, 'doctors/dr_verify_test_report.html', {
#         "test_orders": test_orders,
#         "test_results": test_results
#     })

# @login_required(login_url='/login/')
# def dr_verify_test_report(request):
#     user = request.user
#     if not user.is_authenticated or user.role != "Doctor":
#         messages.error(request, "You are not authorized to view this page.")  
#         return redirect('login')

#     doctor = Doctor.objects.get(user=user)

#     from .models import TestOrder, TestResult
#     # ✅ Make sure TestOrders are filtered by doctor
#     test_orders = TestOrder.objects.filter(doctor=doctor)

#     # ✅ Fetch all TestResults linked to those orders
#     test_results = TestResult.objects.filter(test_order__in=test_orders)

#     if request.method == "POST":
#         result_id = request.POST.get("result_id")
#         prescription = request.POST.get("dr_prescription")

#         if result_id and prescription:
#             try:
#                 result = TestResult.objects.get(id=result_id)
#                 result.dr_prescription = prescription
#                 result.save()
#                 messages.success(request, f"Prescription added for Report #{result_id}")
#             except TestResult.DoesNotExist:
#                 messages.error(request, "Invalid report selected.")

#         return redirect("dr_verify_test_report")

#     return render(
#         request,
#         "doctors/dr_verify_test_report.html",
#         {"test_orders": test_orders, "test_results": test_results},
#     )


@login_required(login_url='/login/')
def dr_verify_test_report(request):
    user = request.user
    if not user.is_authenticated or user.role != "Doctor":
        messages.error(request, "You are not authorized to view this page.")  
        return redirect('login')

    doctor = Doctor.objects.get(user=user)

    from .models import TestOrder, TestResult
    test_orders = TestOrder.objects.filter(doctor=doctor)
    test_results = TestResult.objects.filter(test_order__in=test_orders)

    if request.method == "POST":
        result_id = request.POST.get("result_id")
        prescription = request.POST.get("dr_prescription")

        if result_id and prescription:
            try:
                result = TestResult.objects.get(id=result_id, test_order__doctor=doctor)
                result.dr_prescription = prescription
                result.save()
                messages.success(request, f"Prescription saved for Report #{result.id}")
            except TestResult.DoesNotExist:
                messages.error(request, "Invalid report selected.")

        return redirect("dr_verify_test_report")

    return render(
        request,
        "doctors/dr_verify_test_report.html",
        {"test_results": test_results},
    )



def home(request):
    return render(request, 'home.html')