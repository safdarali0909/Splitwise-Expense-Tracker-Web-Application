from django.shortcuts import render
from django.contrib.auth.models import User

from Personal_Expense.models import PersonalExpense
from FlatMate_Expense.models import Group, Expense as FlatmateExpense
from Travel_Expense.models import Trip, Expense as TravelExpense
from django.db.models import Sum
from datetime import datetime
from django.utils import timezone
import json


# Create your views here.
def index(request):
    return render(request, 'Base/Index.html')

def Personal(request):
    return render(request, 'Base/personal.html')

def Overview(request):

    user = request.user
    now = timezone.now()
    cm, cy = now.month, now.year

    # =========================
    # PERSONAL
    # =========================
    personal = PersonalExpense.objects.filter(user=user)

    p_total = personal.aggregate(total=Sum('amount'))['total'] or 0

    p_this_month = personal.filter(
        date__month=cm,
        date__year=cy
    ).aggregate(total=Sum('amount'))['total'] or 0

    # =========================
    # FLATMATE (if exists)
    # =========================
    f_total = 0
    flatmate = []
    # flatmate = FlatmateExpense.objects.filter(user=user)
    # f_total = flatmate.aggregate(total=Sum('amount'))['total'] or 0

    # =========================
    # TRAVEL (if exists)
    # =========================
    t_total = 0
    trips_count = 0
    travel = []
    # travel = TravelExpense.objects.filter(user=user)
    # t_total = travel.aggregate(total=Sum('amount'))['total'] or 0
    # trips_count = Trip.objects.filter(user=user).count()

    # =========================
    # GRAND TOTAL
    # =========================
    total = p_total + f_total + t_total

    # =========================
    # THIS MONTH TOTAL
    # =========================
    this_month_total = p_this_month

    # =========================
    # TOTAL COUNT
    # =========================
    total_count = personal.count()

    # =========================
    # RECENT TRANSACTIONS
    # =========================
    recent = list(personal.order_by('-date')[:10].values(
        'name', 'category', 'date', 'amount'
    ))

    # =========================
    # MONTHLY BAR CHART DATA (Last 6 months)
    # =========================
    months = []
    month_totals = []

    for i in range(5, -1, -1):
        d = datetime(cy, cm, 1) - timezone.timedelta(days=30*i)
        m = d.month
        y = d.year

        total_m = personal.filter(
            date__month=m,
            date__year=y
        ).aggregate(total=Sum('amount'))['total'] or 0

        months.append(d.strftime("%b"))
        month_totals.append(float(total_m))

    context = {
        'total': total,
        'this_month_total': this_month_total,
        'total_count': total_count,
        'trips_count': trips_count,

        'p_total': p_total,
        'f_total': f_total,
        't_total': t_total,

        'personal': personal,
        'flatmate': flatmate,

        'recent_transactions': recent,

        # Chart Data
        'donut_data': json.dumps([
            {'label': 'Personal', 'value': float(p_total)},
            {'label': 'Flatmate', 'value': float(f_total)},
            {'label': 'Travel', 'value': float(t_total)},
        ]),

        'bar_labels': json.dumps(months),
        'bar_values': json.dumps(month_totals),

        'now': now,
    }

    return render(request, 'Overview/overview.html', context)


   