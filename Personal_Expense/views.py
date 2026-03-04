from django.shortcuts import render,redirect
from .models import PersonalExpense
import json
from django.db.models import Sum
from datetime import datetime
from django.contrib import messages
# Create your views here.
def personal_expense(request):

    if request.method == "POST":
        name = request.POST.get('name')
        amount = request.POST.get('amount')
        category = request.POST.get('category')
        date = request.POST.get('date')

        PersonalExpense.objects.create(
            user=request.user,
            name=name,
            amount=amount,
            category=category,
            date=date
        )
        messages.success(request, 'Expense added successfully!')

        return redirect('personal')

    # Get all expenses for the user
    expenses = PersonalExpense.objects.filter(user=request.user)

    # ========================
    # Compute Stats
    # ========================
    total_spent = expenses.aggregate(total=Sum('amount'))['total'] or 0

    now = datetime.now()
    this_month_expenses = expenses.filter(date__year=now.year, date__month=now.month)
    month_total = this_month_expenses.aggregate(total=Sum('amount'))['total'] or 0
    month_entries = this_month_expenses.count()

    day_count = now.day
    daily_average = month_total / day_count if day_count > 0 else 0

    top_category = (
        expenses
        .values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
        .first()
    )
    top_category_name = top_category['category'] if top_category else 'N/A'

    # ========================
    # Prepare JSON for JS (charts)
    # ========================
    expenses_data = [
        {
            "id": e.id,
            "name": e.name,
            "amount": float(e.amount),   # Decimal → float
            "category": e.category,
            "date": e.date.strftime("%Y-%m-%d")  # date → string
        }
        for e in expenses
    ]
    expenses_json = json.dumps(expenses_data)

    return render(request, 'Personal_Expense/personal.html', {
        'expenses_json': expenses_json,
        'expenses': expenses,
        'total_spent': total_spent,
        'total_transactions': expenses.count(),
        'month_total': month_total,
        'month_entries': month_entries,
        'daily_average': daily_average,
        'top_category': top_category_name,
    })
    # return render(request, 'Personal_Expense/personal.html')