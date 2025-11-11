from django.db import models


class Account(models.Model):
    family = models.CharField(max_length=50)
    category = models.CharField(max_length=50)
    holder = models.CharField(max_length=50)
    currency = models.CharField(max_length=3)
    is_active = models.BooleanField(default=True)


class MonthlyEntry(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    month = models.CharField(max_length=7)  # YYYY-MM
    net_balance = models.FloatField(default=0)
    net_euro_balance = models.FloatField(default=0)
    expense = models.FloatField(default=0)
    revenue = models.FloatField(default=0)
    internal_in = models.FloatField(default=0)
    internal_out = models.FloatField(default=0)

    def deduct_internal_transfer(self):
        self.expense = max(self.expense - self.internal_out,0)
        self.revenue = max(self.revenue - self.internal_in,0)

