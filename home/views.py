from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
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
    return render(request, 'core/register.html')

@login_required
def dashboard(request):
    return render(request, 'core/dashboard.html')