from datetime import datetime

from django.shortcuts import render
from django.http import HttpResponse

from .domain import SimpleEntry
from .schemas import BalanceUpdateForm
from .services import execute_transfer, update_balance, update_expenses_and_revenue
from .utils import base_context  # si tu la mets dans utils.py, sinon importe localement

# ----------------- Vue principale -----------------

def dashboard(request):
    current_month = request.GET.get("month") or datetime.now().strftime("%Y-%m")
    ctx = base_context(request,current_month, active_tab=request.GET.get("tab", "movement"))
    return render(request, "dashboard.html", ctx)
# ----------------- Panneau principal -----------------

def panel_fragment(request):
    current_month = request.POST.get('month') or datetime.now().strftime("%Y-%m")
    tab = request.GET.get("tab", "movement")
    ctx = base_context(request,current_month, active_tab=tab)
    return render(request, f"components/movement_panel.html", ctx)


# ----------------- Actions HTMX -----------------

def month_selection(request):
    current_month = request.GET.get("month") or datetime.now().strftime("%Y-%m")
    ctx = {'current_month': current_month}
    return render(request, "components/navbar.html", ctx)

def update_account_declaration(request):
    current_month = request.POST["month"]

    if request.method != "POST":
        return HttpResponse(status=405)
    account_id = int(request.POST.get("account"))
    month = request.POST.get("month")
    amount = float(request.POST.get("balance"))
    types = request.POST.get('type')

    try:
        update_expenses_and_revenue(account_id, month, types,amount)
    except Exception as e:
        return HttpResponse(f"Error: {e}", status=400)
    return _htmx_response(request, current_month,"declaration", "Movement saved")


def balance_update(request):
    current_month = request.POST["month"]
    if request.method != "POST":
        return HttpResponse(status=405)
    update_balance(
        account_id=int(request.POST["account"]),
        month=request.POST["month"],
        balance=float(request.POST["balance"]),
    )

    return _htmx_response(request, current_month,"balance", "Balance updated")


def transfer_execute(request):
    current_month = request.POST["month"]

    if request.method != "POST":
        return HttpResponse(status=405)

    execute_transfer(
        date_iso=request.POST["month"],
        from_account=int(request.POST["from_account"]),
        to_account=int(request.POST["to_account"]),
        from_amount=float(request.POST["from_amount"]),
        fx_override=float(request.POST["fx_override"]) if request.POST.get("fx_override") else None,
    )

    return _htmx_response(request, current_month,"transfer", "Transfer executed")


# ----------------- Helper commun -----------------

def _htmx_response(request,current_month:str, active_tab: str, message: str):
    """Rend le panneau HTMX et envoie un event pour afficher un toast."""
    ctx = base_context(request,current_month, active_tab=active_tab)
    response = render(request, f"components/summary_table.html", ctx)
    response["HX-Trigger"] = f"toast:{message}"
    return response