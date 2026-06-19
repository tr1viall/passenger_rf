from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('application/', views.create_application, name='application'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
]
