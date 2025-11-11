from django.shortcuts import render
from django.http import HttpResponse

from .domain import SimpleEntry
from .schemas import BalanceUpdateForm
from .services import execute_transfer, update_balance, line_movement
from .utils import base_context  # si tu la mets dans utils.py, sinon importe localement

# ----------------- Vue principale -----------------

def dashboard(request):
    """Page complète avec le dashboard entier."""
    ctx = base_context(request, active_tab=request.GET.get("tab", "movement"))
    return render(request, "dashboard.html", ctx)
# ----------------- Panneau principal -----------------

def panel_fragment(request):
    """Retourne uniquement le panneau HTMX (changement d’onglet)."""
    tab = request.GET.get("tab", "movement")
    ctx = base_context(request, active_tab=tab)
    return render(request, f"components/movement_panel.html", ctx)


# ----------------- Actions HTMX -----------------

def movement_create(request):
    """Ajoute une dépense ou un revenu via service."""
    if request.method != "POST":
        return HttpResponse(status=405)
    account_id = int(request.POST["account"])
    month = request.POST["month"]
    se = SimpleEntry(
        expense=float(request.POST["expense"]),
        revenue=float(request.POST["revenue"]),
    )
    try:
        line_movement(account_id, month, se)
    except Exception as e:
        return HttpResponse(f"Error: {e}", status=400)


    return _htmx_response(request, "movement", "Movement saved")


def balance_update(request):
    """Met à jour un solde mensuel."""
    if request.method != "POST":
        return HttpResponse(status=405)
    update_balance(
        account_id=int(request.POST["account"]),
        month=request.POST["month"],
        balance=float(request.POST["balance"]),
    )

    return _htmx_response(request, "balance", "Balance updated")


def transfer_execute(request):
    """Exécute un transfert interne entre comptes."""
    if request.method != "POST":
        return HttpResponse(status=405)

    execute_transfer(
        date_iso=request.POST["month"],
        from_account=int(request.POST["from_account"]),
        to_account=int(request.POST["to_account"]),
        from_amount=float(request.POST["from_amount"]),
        fx_override=float(request.POST["fx_override"]) if request.POST.get("fx_override") else None,
    )

    return _htmx_response(request, "transfer", "Transfer executed")


# ----------------- Helper commun -----------------

def _htmx_response(request, active_tab: str, message: str):
    """Rend le panneau HTMX et envoie un event pour afficher un toast."""
    ctx = base_context(request, active_tab=active_tab)
    response = render(request, f"components/{active_tab}_form.html", ctx)
    response["HX-Trigger"] = f"toast:{message}"
    return response