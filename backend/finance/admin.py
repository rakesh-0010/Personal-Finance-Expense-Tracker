from django.contrib import admin
from .models import Transaction,Budget,SavingsGoal,FinancialDocument
admin.site.register([Transaction,Budget,SavingsGoal,FinancialDocument])
