from django.urls import path
import finance.views as fv

urlpatterns = [
    path("", fv.dashboard, name="dashboard"),
    path("panel-fragment/", fv.panel_fragment, name="panel-fragment"),
    path("month-selection/",fv.month_selection,name ='month-selection'),
    path("declaration/create/", fv.update_account_declaration, name="declaration-create"),
    path("balance/update/", fv.balance_update, name="balance-update"),
    path("transfer/execute/", fv.transfer_execute, name="transfer-execute"),
]