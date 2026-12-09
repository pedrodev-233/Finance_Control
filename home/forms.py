from decimal import Decimal
from django import forms
from .models import FinancialGoal, Mysavings
from django.contrib.auth.models import User


class SavingsMovementForm(forms.Form):
    kind = forms.ChoiceField(choices=Mysavings.KIND_CHOICES)
    amount = forms.DecimalField(
        min_value=Decimal('0.01'),
        max_digits=10,
        decimal_places=2,
    )


class FinancialGoalForm(forms.ModelForm):
    class Meta:
        model = FinancialGoal
        fields = ('title', 'target_amount')

class RegisterUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'password')
