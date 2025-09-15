from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_page, name='logout'),
    path('lab_manager_dashboard/', views.lab_manager_dashboard, name='lab_manager_dashboard'),
    path('add_lab_technician/', views.add_lab_technician, name='add_lab_technician'),
    path('add_test_type/', views.add_test_type, name='add_test_type'),
    path('make_test_order/', views.make_test_order, name='make_test_order'),
    path('schedule_test/', views.schedule_test, name='schedule_test'),
    path('patient_schedule_test/', views.patient_schedule_test, name='patient_schedule_test'),
    path('dr_make_test_order/', views.dr_make_test_order, name='dr_make_test_order'),
    path('add_test_result/', views.add_test_result, name='add_test_result'),
    path('verify_test_report/', views.verify_test_report, name='verify_test_report'),
    path('total_reports/', views.total_reports, name='total_reports'),
    path('patient_verify_test_report/', views.patien_verify_test_report, name='patient_verify_test_report'),
    path('dr_verify_test_report/', views.dr_verify_test_report, name='dr_verify_test_report'),
    path('', views.home, name='home'),
    
]
