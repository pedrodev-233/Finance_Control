from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models
from django.core.validators import MinValueValidator

# Create your models here.
class Mysavings(models.Model):  # --> Responsável por representar as movimentações de poupança do usuário
    DEPOSIT = 'deposit'
    WITHDRAWAL = 'withdrawal'
    KIND_CHOICES = (
        (DEPOSIT, 'Depósito'),
        (WITHDRAWAL, 'Retirada'),
    )

    owner = models.ForeignKey(User, related_name='mysavings', on_delete=models.CASCADE)
    value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default=DEPOSIT)


class FinancialGoal(models.Model):  # Armazena metas financeiras e acompanha o valor já poupado.
    owner = models.ForeignKey(User, related_name='financial_goals', on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    target_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    saved_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    deadline = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('deadline', '-created_at')
        indexes = [
            models.Index(fields=('owner', 'deadline'), name='home_goal_owner_deadline_idx'),
        ]

    @property
    def progress_percent(self):
        if self.target_amount <= 0:
            return 0
        return min(int(self.saved_amount * 100 / self.target_amount), 100)

    def __str__(self):
        return self.title