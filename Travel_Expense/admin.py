from django.contrib import admin
from .models import Trip, TripMember, Expense, ExpenseSplit
# Register your models here.

admin.site.register(Trip)
admin.site.register(TripMember)
admin.site.register(Expense)
admin.site.register(ExpenseSplit)

