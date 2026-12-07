from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import TransactionViewSet,BudgetViewSet,GoalViewSet,DocumentViewSet,dashboard_view,monthly_report
router=DefaultRouter(); router.register('transactions',TransactionViewSet); router.register('budgets',BudgetViewSet); router.register('goals',GoalViewSet); router.register('documents',DocumentViewSet)
urlpatterns=[path('',include(router.urls)),path('dashboard/',dashboard_view),path('reports/monthly/',monthly_report)]
