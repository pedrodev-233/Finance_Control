from django.urls import path
from .views import index, authentication, dashboard, register

urlpatterns = [
    path('', index, name='index'),
    path('authentication/', authentication, name='authentication'),
    path('register/', register, name='register'),
    path('dashboard/', dashboard, name='dashboard')
]