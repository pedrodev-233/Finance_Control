from django.urls import path
from .views import (
    add_financial_goal,
    authentication,
    dashboard,
    index,
    register,
    update_savings,
)

urlpatterns = [
    path('', index, name='index'),
    path('authentication/', authentication, name='authentication'),
    path('register/', register, name='register'),
    path('dashboard/', dashboard, name='dashboard'),
    path('dashboard/savings/', update_savings, name='update_savings'),
    path('dashboard/goals/', add_financial_goal, name='add_financial_goal'),
]