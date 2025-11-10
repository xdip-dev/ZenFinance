from django.shortcuts import render
from django.http import HttpResponse
from .utils import base_context  # si tu la mets dans utils.py, sinon importe localement

# ----------------- Vue principale -----------------

def dashboard(request):
    """Page complète avec le dashboard entier."""
    ctx = base_context(request, active_tab=request.GET.get("tab", "movement"))
    return render(request, "dashboard.html", ctx)

# ----------------- Fragment du panneau droit -----------------

def panel_fragment(request):
    """Retourne uniquement le panneau (utilisé par htmx pour changer d’onglet)."""
    tab = request.GET.get("tab", "movement")
    ctx = base_context(request, active_tab=tab)
    return render(request, "components/movement_panel.html", ctx)

# ----------------- Actions via htmx -----------------

def movement_create(request):
    if request.method == "POST":
        # ... logique métier ici ...
        ctx = base_context(request, active_tab="movement")
        response = render(request, "components/movement_panel.html", ctx)
        response["HX-Trigger"] = "toast:Movement saved"
        return response
    return HttpResponse(status=405)


def balance_update(request):
    if request.method == "POST":
        # ... logique métier ici ...
        ctx = base_context(request, active_tab="balance")
        response = render(request, "components/movement_panel.html", ctx)
        response["HX-Trigger"] = "toast:Balance updated"
        return response
    return HttpResponse(status=405)


def transfer_execute(request):
    if request.method == "POST":
        # ... logique métier ici ...
        ctx = base_context(request, active_tab="transfer")
        response = render(request, "components/movement_panel.html", ctx)
        response["HX-Trigger"] = "toast:Transfer executed"
        return response
    return HttpResponse(status=405)