from django.db import models


class Account(models.Model):
    family = models.CharField(max_length=50)
    category = models.CharField(max_length=50)
    holder = models.CharField(max_length=50)
    currency = models.CharField(max_length=3)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.holder} - {self.category} - ({self.currency})"


class MonthlyEntry(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    month = models.CharField(max_length=7)  # YYYY-MM
    net_balance = models.FloatField(default=0)
    net_euro_balance = models.FloatField(default=0)
    expense = models.FloatField(default=0)
    revenue = models.FloatField(default=0)
    internal_in = models.FloatField(default=0)
    internal_out = models.FloatField(default=0)
    base_expense = models.FloatField(default=0)
    base_revenue = models.FloatField(default=0)
    flag_modifications = models.BooleanField(default=False)

    def deduct_internal_transfer(self)->None:
        # if self.internal_out == 0 and self.flag_modifications == True:
        #     self.expense = self.base_expense
        #     self.revenue = self.base_revenue
        #     return
        self.flag_modifications = True
        self.expense = round(max(self.expense - self.internal_out,0),1)
        self.revenue = round(max(self.revenue - self.internal_in,0),1)

    def revert_to_base(self)->None:
        self.expense = self.base_expense
        self.revenue = self.base_revenue

    def sync_base_values(self)->None:
            self.base_expense = self.expense
            self.base_revenue = self.revenue

    def values_to_dict(self)->dict[str,float]:
        return {
            'balance': self.net_balance,
            'euro_balance': self.net_euro_balance,
            "expense": self.expense,
            "revenue": self.revenue,
            "internal_in": self.internal_in,
            "internal_out": self.internal_out,
        }
