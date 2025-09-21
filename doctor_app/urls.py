from django.contrib import admin
from django.urls import path, include
from hospital import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("book/", views.book_appointment, name="book_appointment"),
    path("signup/", views.signup_view, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
# new appointment page
    path("appointment/", views.appointment_view, name="appointment"),
    path('', include('hospital.urls')),  # your hospital app urls
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
]
