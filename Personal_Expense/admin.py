from django.contrib import admin
from .models import PersonalExpense
# Register your models here.

@admin.register(PersonalExpense)
class PersonalExpenseAdmin(admin.ModelAdmin):
    list_display = ('name', 'amount', 'category', 'date', 'user')
    list_filter = ('category', 'date')
    search_fields = ('name', 'user__username')