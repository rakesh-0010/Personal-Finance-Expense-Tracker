from rest_framework import serializers
from .models import Transaction,Budget,SavingsGoal,FinancialDocument
class OwnedSerializer(serializers.ModelSerializer):
    def create(self,validated_data): validated_data['user']=self.context['request'].user; return super().create(validated_data)
class TransactionSerializer(OwnedSerializer):
    class Meta: model=Transaction; exclude=['user','created_at']
class BudgetSerializer(OwnedSerializer):
    class Meta: model=Budget; exclude=['user']
class GoalSerializer(OwnedSerializer):
    class Meta: model=SavingsGoal; exclude=['user','created_at']
class DocumentSerializer(serializers.ModelSerializer):
    class Meta: model=FinancialDocument; fields=['id','original_name','status','uploaded_at']
