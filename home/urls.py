from django.urls import path
from .views import index, authentication

urlpatterns = [
    path('', index, name='index'),
    path('authentication/', authentication, name='authentication'),
]