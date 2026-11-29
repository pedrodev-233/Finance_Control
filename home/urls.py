from django.urls import path
from .views import index, authentication, dashboard

urlpatterns = [
    path('', index, name='index'),
    path('authentication/', authentication, name='authentication'),
    path('dashboard/', dashboard, name='dashboard')
]