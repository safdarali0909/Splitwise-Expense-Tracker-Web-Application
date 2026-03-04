from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Group, Expense
from django.contrib.auth.decorators import login_required
from datetime import datetime
from django.contrib import messages

# Redirect /flatmate/ to the first group of the logged-in user
@login_required
def redirect_to_group(request):
    group = Group.objects.filter(members=request.user).first()
    if not group:
        # Create a new group if user has none
        group = Group.objects.create(name=f"{request.user.username}'s Group")
        group.members.add(request.user)
    return redirect('flatmate:home', group_id=group.id)

# Show flatmate page for a specific group



@login_required
def group_home(request, group_id):
    group = get_object_or_404(Group, id=group_id)

    # ===============================
    # ADD FLATMATE
    # ===============================
    if request.method == "POST":

    # -------------------------------
    # ADD FLATMATE
    # -------------------------------
       if "add_flatmate" in request.POST:
         username = request.POST.get("fmName")

         try:
            user_to_add = User.objects.get(username=username)

            if user_to_add in group.members.all():
                messages.warning(request, f"{username} is already in the group.")
            else:
                group.members.add(user_to_add)
                messages.success(request, f"{username} added successfully.")

         except User.DoesNotExist:
            messages.error(request, f"User '{username}' does not exist.")

         return redirect('flatmate:home', group_id=group.id)

    # -------------------------------
    # ADD EXPENSE
    # -------------------------------
       elif "add_expense" in request.POST:

            name = request.POST.get("feName")
            amount = request.POST.get("feAmount")
            category = request.POST.get("feCategory")
            paid_by_username = request.POST.get("fePaidBy")
            date = request.POST.get("feDate")
            split_usernames = request.POST.getlist("splitUsers")

            try:
                paid_by_user = User.objects.get(username=paid_by_username)

                # 1️⃣ Create expense first
                expense = Expense.objects.create(
                    group=group,
                    name=name,  # ✅ FIXED
                    amount=amount,  # DecimalField handles string fine
                    category=category,
                    paid_by=paid_by_user,
                    date=date
                )


                # 2️⃣ Add split users (ManyToMany must be added AFTER save)
                for username in split_usernames:
                    user = User.objects.get(username=username)
                    expense.split_users.add(user)

                messages.success(request, "Expense added successfully.")

            except Exception as e:
                messages.error(request, f"Error: {str(e)}")

            return redirect('flatmate:home', group_id=group.id)
 
    # ===============================
    # DATA FETCH
    # ===============================
    flatmates = group.members.all()
    expenses = Expense.objects.filter(group=group)
    num_expenses = expenses.count()

    total_shared = sum(e.amount for e in expenses)
    total_members = flatmates.count()
    avg_per_person = total_shared / total_members if total_members > 0 else 0

    # ===============================
    # CALCULATE MEMBER BALANCES
    # ===============================
    member_data = []

    for member in flatmates:
        total_paid = sum(e.amount for e in expenses if e.paid_by == member)
        balance = round(total_paid - avg_per_person, 2)

        member_data.append({
        "user": member,
        "total_paid": total_paid,
        "balance": balance,          # original
        "abs_balance": abs(balance),
        "temp_balance": balance,     # for settlement only
    })

    # ===============================
    # SETTLEMENT LOGIC
    # ===============================
    settlement = []

    creditors = [m for m in member_data if m["temp_balance"] > 0]
    debtors = [m for m in member_data if m["temp_balance"] < 0]

    for debtor in debtors:
        debt = abs(debtor["temp_balance"])

        for creditor in creditors:
            if debt == 0:
                break

            if creditor["balance"] <= 0:
                continue

            pay_amount = min(debt, creditor["balance"])

            settlement.append({
                "from": debtor["user"].username,
                "to": creditor["user"].username,
                "amount": round(pay_amount, 2)
            })

            debtor["temp_balance"] += pay_amount
            creditor["temp_balance"] -= pay_amount
            debt -= pay_amount

    # ===============================
    # CONTEXT
    # ===============================
    context = {
        "group": group,
        "flatmates": member_data,   # 🔥 VERY IMPORTANT CHANGE
        "expenses": expenses,
        "settlement": settlement,
        "total_shared": total_shared,
        "num_expenses": num_expenses,
        "avg_per_person": round(avg_per_person, 2),
        "today": datetime.today().date()
    }

    return render(request, "FlatMate_Expense/flatmate.html", context)