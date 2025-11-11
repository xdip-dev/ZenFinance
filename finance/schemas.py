from django import forms

class BalanceUpdateForm(forms.Form):
    account_id = forms.IntegerField(min_value=1)
    month = forms.RegexField(regex=r"^\\d{4}-\\d{2}$")
    solde = forms.FloatField(min_value=0)