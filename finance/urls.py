from django.urls import path
import finance.views as fv

urlpatterns = [
    path("", fv.dashboard, name="dashboard"),
    path("panel-fragment/", fv.panel_fragment, name="panel-fragment"),
    path("movement/create/", fv.movement_create, name="movement-create"),
    path("balance/update/", fv.balance_update, name="balance-update"),
    path("transfer/execute/", fv.transfer_execute, name="transfer-execute"),
]