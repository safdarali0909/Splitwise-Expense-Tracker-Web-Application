from django.db import models
from django.contrib.auth.models import User


class Trip(models.Model):
    name = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    total_budget = models.DecimalField(max_digits=12, decimal_places=2)
    start_date = models.DateField()
    end_date = models.DateField()
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="travel_created_trips"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def total_spent(self):
        return sum(expense.amount for expense in self.expenses.all())

    @property
    def remaining_budget(self):
        return self.total_budget - self.total_spent


class TripMember(models.Model):
    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name="members"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="travel_trip_memberships"
    )

    def __str__(self):
        return f"{self.user.username} - {self.trip.name}"


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('transport', 'Transport'),
        ('food', 'Food'),
        ('hotel', 'Hotel'),
        ('shopping', 'Shopping'),
        ('entertainment', 'Entertainment'),
        ('other', 'Other'),
    ]

    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name="expenses"
    )

    name = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)

    paid_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="travel_paid_expenses"  # ✅ FIXED
    )

    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.trip.name}"


class ExpenseSplit(models.Model):
    expense = models.ForeignKey(
        Expense,
        on_delete=models.CASCADE,
        related_name="splits"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="travel_expense_splits"
    )

    amount_owed = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.user.username} owes {self.amount_owed}"