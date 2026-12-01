from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required

# Create your views here.
def index(request):
    return render(request, 'core/index.html')

def authentication(request):
    if request.method == 'POST':
        nome = request.POST.get('username')
        senha = request.POST.get('password')
        user = authenticate(request, username=nome, password=senha)

        if user is not None and user.is_superuser:
            login(request, user)
            return redirect('dashboard')

        if user is not None:
            login(request, user)
            return redirect('dashboard')

    return render(request, 'core/authentication.html')

def register(request):
    name = ''
    password = ''
    email = ''

    if request.method == 'POST':
            name = request.POST.get('username')
            password = request.POST.get('password')
            email = request.POST.get('email')

    new_user = User.objects.create_user(username=name, password=password, email=email)

    if new_user is not None:
        login(request, new_user)
        return redirect('dashboard')

    return render(request, 'core/register.html')

@login_required
def dashboard(request):
    return render(request, 'core/dashboard.html')