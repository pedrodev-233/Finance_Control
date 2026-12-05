from django.urls import path
from .views import (
    add_financial_goal,
    authentication,
    dashboard,
    index,
    register,
    delete_user,
    index,
    register,
    set_user_active_status,
    superuser_dashboard,

    update_savings,
)

urlpatterns = [
    path('', index, name='index'),
    path('authentication/', authentication, name='authentication'),
    path('register/', register, name='register'),
    path('dashboard/', dashboard, name='dashboard'),
    path('superuser/', superuser_dashboard, name='superuser_dashboard'),
    path('superuser/users/delete/', delete_user, name='delete_user'),
    path('superuser/users/status/', set_user_active_status, name='set_user_active_status'),
    path('dashboard/savings/', update_savings, name='update_savings'),
    path('dashboard/goals/', add_financial_goal, name='add_financial_goal'),
]