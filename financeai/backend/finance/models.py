from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
class Transaction(models.Model):
    INCOME='income'; EXPENSE='expense'
    TYPE_CHOICES=[(INCOME,'Income'),(EXPENSE,'Expense')]
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='transactions')
    kind=models.CharField(max_length=10,choices=TYPE_CHOICES)
    title=models.CharField(max_length=120)
    category=models.CharField(max_length=60)
    amount=models.DecimalField(max_digits=12,decimal_places=2,validators=[MinValueValidator(0.01)])
    date=models.DateField()
    notes=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-date','-id']
class Budget(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='budgets')
    category=models.CharField(max_length=60)
    amount=models.DecimalField(max_digits=12,decimal_places=2,validators=[MinValueValidator(0.01)])
    month=models.DateField(help_text='Use the first day of the budget month')
    class Meta: unique_together=('user','category','month')
class SavingsGoal(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='goals')
    title=models.CharField(max_length=120)
    target_amount=models.DecimalField(max_digits=12,decimal_places=2,validators=[MinValueValidator(0.01)])
    saved_amount=models.DecimalField(max_digits=12,decimal_places=2,default=0,validators=[MinValueValidator(0)])
    target_date=models.DateField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
class FinancialDocument(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='documents')
    file=models.FileField(upload_to='financial_docs/%Y/%m/')
    original_name=models.CharField(max_length=255)
    extracted_text=models.TextField(blank=True)
    status=models.CharField(max_length=20,default='processing')
    uploaded_at=models.DateTimeField(auto_now_add=True)
