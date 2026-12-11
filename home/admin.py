from django.contrib import admin

from .models import FinancialGoal, Mysavings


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
