from decimal import Decimal

from django.contrib.auth.models import User
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.utils import timezone

# Create your models here.
class Mysavings(models.Model):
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


class Category(models.Model):
    INCOME = 'income'
    EXPENSE = 'expense'
    KIND_CHOICES = (
        (INCOME, 'Entrada'),
        (EXPENSE, 'Despesa'),
    )

    owner = models.ForeignKey(User, related_name='categories', on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    kind = models.CharField(max_length=8, choices=KIND_CHOICES)

    class Meta:
        ordering = ('name',)
        constraints = [
            models.UniqueConstraint(
                fields=('owner', 'name', 'kind'),
                name='home_cat_owner_name_kind_uniq',
            ),
        ]

    def __str__(self):
        return self.name


class Transaction(models.Model):
    INCOME = Category.INCOME
    EXPENSE = Category.EXPENSE
    KIND_CHOICES = Category.KIND_CHOICES

    owner = models.ForeignKey(User, related_name='transactions', on_delete=models.CASCADE)
    description = models.CharField(max_length=160)
    kind = models.CharField(max_length=8, choices=KIND_CHOICES)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    date = models.DateField(default=timezone.localdate)
    category = models.ForeignKey(
        Category,
        related_name='transactions',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-date', '-created_at')
        indexes = [
            models.Index(fields=('owner', 'date'), name='home_trans_owner_date_idx'),
        ]

    def clean(self):
        super().clean()
        if self.category_id and self.owner_id:
            category = self.category
            if category.owner_id != self.owner_id:
                raise ValidationError({'category': 'A categoria deve pertencer ao mesmo usuário.'})
            if category.kind != self.kind:
                raise ValidationError({'category': 'A categoria deve ser do mesmo tipo da movimentação.'})

    def __str__(self):
        return self.description


class FinancialGoal(models.Model):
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