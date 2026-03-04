from django.db import models
from django.contrib.auth.models import User
# Create your models here.
class Group(models.Model):
    name = models.CharField(max_length=50, unique=True)
    members = models.ManyToManyField(User, related_name='flatmate_groups')

    def __str__(self):
        return self.name


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('Rent', 'Rent'),
        ('Bills', 'Bills'),
        ('Groceries', 'Groceries'),
        ('Food', 'Food'),
        ('Entertainment', 'Entertainment'),
        ('Other', 'Other'),
    ]

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='expenses')
    name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    paid_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='paid_expenses')
    split_users = models.ManyToManyField(User, related_name='shared_expenses')
    date = models.DateField()

    def __str__(self):
        return f"{self.name} - {self.amount} ({self.group.name})"