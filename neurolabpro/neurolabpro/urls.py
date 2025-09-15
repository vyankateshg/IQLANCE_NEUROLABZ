# """
# URL configuration for neurolabpro project.

# The `urlpatterns` list routes URLs to views. For more information please see:
#     https://docs.djangoproject.com/en/5.2/topics/http/urls/
# Examples:
# Function views
#     1. Add an import:  from my_app import views
#     2. Add a URL to urlpatterns:  path('', views.home, name='home')
# Class-based views
#     1. Add an import:  from other_app.views import Home
#     2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
# Including another URLconf
#     1. Import the include() function: from django.urls import include, path
#     2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
# """
# from django.contrib import admin
# from django.urls import path
# from lab_app.views import *

# # for image 
# from django.conf.urls.static import static
# from django.conf import settings
# from django.contrib.staticfiles.urls import staticfiles_urlpatterns
# # from django.urls import path
# # from . import views   # or from your app import views

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     # path('',home, name='home'),
#     path('register/', register, name='register'),
#     path('login/', login_page, name='login'),
#     path('logout/', logout_page, name='logout'),
#     path('lab_manager_dashboard/', lab_manager_dashboard, name='lab_manager_dashboard'),
#     path('add_lab_technician/', add_lab_technician, name='add_lab_technician'),
#     path('add_test_type/', add_test_type, name='add_test_type'),
#     path('make_test_order/', make_test_order, name='make_test_order'),
#     path('schedule_test/', schedule_test, name='schedule_test'),
#     path('patient_schedule_test/', patient_schedule_test, name='patient_schedule_test'),
#     path('dr_make_test_order/', dr_make_test_order, name='dr_make_test_order'),
    # path('add_test_result/', add_test_result, name='add_test_result'),
#     path('verify_test_report/', verify_test_report, name='verify_test_report'),
#     path('total_reports/', total_reports, name='total_reports'),
#     path('patient_verify_test_report/', patien_verify_test_report,name='patient_verify_test_report'),
#     path('dr_verify_test_report/', dr_verify_test_report,name='dr_verify_test_report'),
#     path('', home, name='home'),


#     # path('profile/', profile, name='profile'),
#     # path('admin_dashboard/', admin_dashboard, name='admin_dashboard'),
#     # path('doctor_dashboard/', doctor_dashboard, name='doctor_dashboard'),
#     # path('patient_dashboard/', patient_dashboard, name='patient_dashboard'),
# ]
    
# #for images  
# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL,
#                           document_root=settings.MEDIA_ROOT)

# urlpatterns += staticfiles_urlpatterns()


# # urlpatterns = [
# #     path("total_reports/",total_reports, name="total_reports"),
# #     # path("download_reports_pdf/",download_reports_pdf, name="download_reports_pdf"),
# # ]

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.staticfiles.urls import staticfiles_urlpatterns

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('lab_app.urls')),   # include app urls
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

urlpatterns += staticfiles_urlpatterns()
