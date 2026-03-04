from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum

from .models import Trip, TripMember, Expense, ExpenseSplit


# ===============================
# 1️⃣ Travel Dashboard
# ===============================
@login_required
def travel_dashboard(request):
    trips = Trip.objects.filter(created_by=request.user)

    trip_data = []

    for trip in trips:
        expenses = trip.expenses.all()

        # Only members of this trip
        members_qs = TripMember.objects.filter(trip=trip).select_related("user")
        members = []

        for m in members_qs:
            paid = expenses.filter(paid_by=m.user).aggregate(total=Sum("amount"))["total"] or 0
            share = ExpenseSplit.objects.filter(expense__trip=trip, user=m.user).aggregate(total=Sum("amount_owed"))["total"] or 0
            balance = paid - share
            members.append({
                "user": m.user,
                "paid": round(paid, 2),
                "share": round(share, 2),
                "balance": round(balance, 2),
                "balance_color": "success" if balance >= 0 else "danger"
            })

        # Settlement calculation
        creditors = [m.copy() for m in members if m["balance"] > 0]
        debtors = [m.copy() for m in members if m["balance"] < 0]
        settlements = []

        for debtor in debtors:
            debt_amount = abs(debtor["balance"])
            for creditor in creditors:
                if creditor["balance"] <= 0:
                    continue
                pay_amount = min(debt_amount, creditor["balance"])
                if pay_amount > 0:
                    settlements.append({
                        "from_user": debtor["user"],
                        "to_user": creditor["user"],
                        "amount": round(pay_amount, 2)
                    })
                    creditor["balance"] -= pay_amount
                    debt_amount -= pay_amount
                if debt_amount == 0:
                    break

        trip_data.append({
            "trip": trip,
            "members": members,
            "settlements": settlements,
            "expenses": expenses
        })

    selected_trip = trips.first()  # or use a parameter to select trip dynamically

    return render(request, "Travel_Expense/travel.html", {
        "trips": trips,
        "trip_data": trip_data,
        "selected_trip": selected_trip,
    })
# ===============================
# 2️⃣ Create Trip
# ===============================
@login_required
def create_trip(request):
    if request.method == "POST":
        print("POST DATA:", request.POST)

        name = request.POST.get("name")

        if not name:
            return render(request, "Travel_Expense/travel.html", {"error": "Name missing"})

        trip = Trip.objects.create(
            name=name,
            destination=request.POST.get("destination"),
            total_budget=request.POST.get("total_budget"),
            start_date=request.POST.get("start_date"),
            end_date=request.POST.get("end_date"),
            created_by=request.user
        )

        TripMember.objects.create(
            trip=trip,
            user=request.user
        )

        messages.success(request,"Trip Created ✅")
        return redirect("travel_dashboard")

    return render(request, "Travel_Expense/travel.html")

# ===============================
# 3️⃣ Add Friend to Trip
# ===============================
@login_required
def add_friend(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id)

    if request.method == "POST":
        username = request.POST.get("username")

        try:
            user = User.objects.get(username=username)

            TripMember.objects.get_or_create(
                trip=trip,
                user=user
            )

            messages.success(request, "Friend added to trip!")

        except User.DoesNotExist:
            messages.error(request, "User not found!")

    return redirect("travel_dashboard")


# ===============================
# 4️⃣ Add Expense with Equal Split
# ===============================
@login_required
def add_expense(request, trip_id):
    trip = get_object_or_404(Trip, id=trip_id)

    if request.method == "POST":
        name = request.POST.get("name")
        amount = request.POST.get("amount")
        category = request.POST.get("category")
        date = request.POST.get("date")
        paid_by_id = request.POST.get("paid_by")
        paid_by_user = User.objects.get(id=paid_by_id)

        expense = Expense.objects.create(
            trip=trip,
            name=name,
            amount=amount,
            category=category,
            paid_by=paid_by_user,
            date=date
        )

        # Equal Split Among Members
        members = trip.members.all()
        split_amount = float(amount) / members.count()

        for member in members:
            ExpenseSplit.objects.create(
                expense=expense,
                user=member.user,
                amount_owed=split_amount
            )

        messages.success(request, "Expense added successfully!")

    return redirect("travel_dashboard")


# ===============================
# 5️⃣ Trip Detail Page
# ===============================
@login_required
def trip_detail(request, trip_id):
    # 1️⃣ Get the trip object
    trip = get_object_or_404(Trip, id=trip_id)

    # 2️⃣ Get all expenses for this trip
    expenses = trip.expenses.all()

    # 3️⃣ Get all members of the trip
    members_qs = trip.members.select_related("user")

    # 4️⃣ Build members data for cards
    members = []
    for m in members_qs:
        paid = expenses.filter(paid_by=m.user).aggregate(total=Sum("amount"))["total"] or 0
        share = ExpenseSplit.objects.filter(expense__trip=trip, user=m.user).aggregate(total=Sum("amount_owed"))["total"] or 0
        balance = paid - share
        members.append({
            "user": m.user,
            "paid": round(paid, 2),
            "share": round(share, 2),
            "balance": round(balance, 2),
            "balance_color": "success" if balance >= 0 else "danger"
        })

    # 5️⃣ Compute settlements (who owes whom)
    creditors = [m.copy() for m in members if m["balance"] > 0]
    debtors = [m.copy() for m in members if m["balance"] < 0]
    settlements = []

    for debtor in debtors:
        debt_amount = abs(debtor["balance"])
        for creditor in creditors:
            if creditor["balance"] <= 0:
                continue
            pay_amount = min(debt_amount, creditor["balance"])
            if pay_amount > 0:
                settlements.append({
                    "from_user": debtor["user"],
                    "to_user": creditor["user"],
                    "amount": round(pay_amount, 2)
                })
                creditor["balance"] -= pay_amount
                debt_amount -= pay_amount
            if debt_amount == 0:
                break

    # 6️⃣ Render template with context
    context = {
        "trip": trip,
        "members": members,         # for member cards
        "settlements": settlements, # for settlement summary
        "expenses": expenses        # for expense table
    }

    return render(request, "Travel_Expense/travel.html", context)