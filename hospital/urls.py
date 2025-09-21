from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from hospital import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path("appointments/", views.appointment_view, name="appointment_list"),  # Changed to appointment_view
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('book/', views.book_appointment, name='book_appointment'),
]