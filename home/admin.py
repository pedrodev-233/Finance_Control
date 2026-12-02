from django.contrib import admin

from .models import Category, FinancialGoal, Mysavings, Transaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'kind', 'owner')
    list_filter = ('kind',)
    search_fields = ('name', 'owner__username')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('description', 'kind', 'amount', 'date', 'category', 'owner')
    list_filter = ('kind', 'date', 'category')
    search_fields = ('description', 'owner__username', 'category__name')
    date_hierarchy = 'date'


@admin.register(FinancialGoal)
class FinancialGoalAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'target_amount', 'saved_amount', 'deadline')
    list_filter = ('deadline',)
    search_fields = ('title', 'owner__username')


@admin.register(Mysavings)
class MysavingsAdmin(admin.ModelAdmin):
    list_display = ('owner', 'kind', 'value')
    search_fields = ('owner__username',)
    list_filter = ('kind',)
