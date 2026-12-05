from decimal import Decimal
from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404, render, redirect

from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q, Sum
from django.middleware.csrf import get_token

from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import FinancialGoalForm, SavingsMovementForm
from .models import FinancialGoal, Mysavings, Transaction

import yfinance as yf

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
            return redirect('superuser_dashboard')

        if user is not None:
            login(request, user)
            return redirect('dashboard')

    return render(request, 'core/authentication.html')

def register(request):
    if request.method == 'POST':
        nome = request.POST.get('username')
        senha = request.POST.get('password')
        email = request.POST.get('email')

        if nome and senha and email and not User.objects.filter(username=nome).exists():
            user = User.objects.create_user(username=nome, password=senha, email=email)
            login(request, user)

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
    transactions = list(
        Transaction.objects.filter(owner=request.user)
        .select_related('category')
        .order_by('-date', '-created_at')
        .values('description', 'kind', 'amount', 'date', 'category__name')
    )
    savings = list(
        Mysavings.objects.filter(owner=request.user).values('value', 'kind')
    )
    goals = list(
        FinancialGoal.objects.filter(owner=request.user)
        .values('title', 'target_amount', 'saved_amount', 'deadline')
    )

    values = ['BRL=X', 'EURBRL=X', 'BTC-BRL']
    
    dados = yf.download(values, period='1d', interval='1d')
    dolar_value = dados['Close']['BRL=X'].iloc[0]
    euro_value = dados['Close']['EURBRL=X'].iloc[0]
    bitcoin_value = dados['Close']['BTC-BRL'].iloc[0]
    

    return render(request, 'core/dashboard.html', {
        'dashboard_data': {
            'as_of': timezone.localdate(),
            'transactions': transactions,
            'savings': savings,
            'goals': goals,
        },

        'dolar_value': dolar_value,
        'euro_value': euro_value,
        'bitcoin_value': bitcoin_value,})

@login_required
def superuser_dashboard(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    admin_data = {
        'current_user_id': request.user.pk,
        'users': list(
            User.objects.order_by('-date_joined')
            .values('id', 'username', 'email', 'date_joined', 'is_active', 'is_superuser')
        ),
        'transactions': list(
            Transaction.objects.values('kind', 'amount')
        ),
        'savings': list(
            Mysavings.objects.values('kind', 'value')
        ),
        'goals': list(
            FinancialGoal.objects.values('target_amount', 'saved_amount')
        ),
    }
    return render(request, 'core/superuser_dashboard.html', {
        'admin_data': admin_data,
        'csrf_token': get_token(request),

    })


@login_required
@require_POST
def delete_user(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    user_id = request.POST.get('user_id', '')
    if not user_id.isdecimal():
        messages.error(request, 'Selecione uma conta válida para excluir.')
        return redirect('superuser_dashboard')

    user = get_object_or_404(User, pk=int(user_id))
    if user.pk == request.user.pk:
        messages.error(request, 'Você não pode excluir sua própria conta por este painel.')
        return redirect('superuser_dashboard')

    username = user.username
    user.delete()
    messages.success(request, f'A conta "{username}" foi excluída.')
    return redirect('superuser_dashboard')


@login_required
@require_POST
def set_user_active_status(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    user_id = request.POST.get('user_id', '')
    active_value = request.POST.get('is_active', '')
    if not user_id.isdecimal() or active_value not in ('0', '1'):
        messages.error(request, 'Selecione uma conta e um status válidos.')
        return redirect('superuser_dashboard')

    user = get_object_or_404(User, pk=int(user_id))
    if user.pk == request.user.pk:
        messages.error(request, 'Você não pode bloquear sua própria conta por este painel.')
        return redirect('superuser_dashboard')

    user.is_active = active_value == '1'
    user.save(update_fields=['is_active'])
    action = 'reativada' if user.is_active else 'bloqueada'
    messages.success(request, f'A conta "{user.username}" foi {action}.')
    return redirect('superuser_dashboard')


@login_required
@require_POST
def update_savings(request):
    form = SavingsMovementForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Informe um valor válido para atualizar suas economias.')
        return redirect('dashboard')

    kind = form.cleaned_data['kind']
    amount = form.cleaned_data['amount']
    if kind == Mysavings.WITHDRAWAL:
        with transaction.atomic():
            User.objects.select_for_update().get(pk=request.user.pk)
            totals = Mysavings.objects.filter(owner=request.user).aggregate(
                deposits=Sum(
                    'value',
                    filter=Q(kind=Mysavings.DEPOSIT),
                    default=Decimal('0.00'),
                ),
                withdrawals=Sum(
                    'value',
                    filter=Q(kind=Mysavings.WITHDRAWAL),
                    default=Decimal('0.00'),
                ),
            )
            if totals['deposits'] - totals['withdrawals'] < amount:
                messages.error(request, 'A retirada não pode ser maior que suas economias disponíveis.')
                return redirect('dashboard')
            Mysavings.objects.create(owner=request.user, kind=kind, value=amount)
    else:
        Mysavings.objects.create(owner=request.user, kind=kind, value=amount)

    messages.success(request, 'Economias atualizadas.')
    return redirect('dashboard')


@login_required
@require_POST
def add_financial_goal(request):
    form = FinancialGoalForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'Informe um nome e um valor válidos para sua meta.')
        return redirect('dashboard')

    goal = form.save(commit=False)
    goal.owner = request.user
    goal.save()
    messages.success(request, 'Meta financeira criada.')
    return redirect('dashboard')