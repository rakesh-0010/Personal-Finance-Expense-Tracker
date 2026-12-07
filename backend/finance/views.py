import csv, os
from datetime import date
from decimal import Decimal
from django.db.models import Sum
from django.http import HttpResponse
from django.utils.dateparse import parse_date
from rest_framework import viewsets
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser,FormParser
from .models import Transaction,Budget,SavingsGoal,FinancialDocument
from .serializers import TransactionSerializer,BudgetSerializer,GoalSerializer,DocumentSerializer
class OwnedViewSet(viewsets.ModelViewSet):
    def get_queryset(self): return self.queryset.filter(user=self.request.user)
class TransactionViewSet(OwnedViewSet):
    queryset=Transaction.objects.all(); serializer_class=TransactionSerializer
    def get_queryset(self):
        qs=super().get_queryset(); kind=self.request.query_params.get('kind'); month=self.request.query_params.get('month')
        if kind: qs=qs.filter(kind=kind)
        if month: qs=qs.filter(date__startswith=month)
        return qs
class BudgetViewSet(OwnedViewSet): queryset=Budget.objects.all(); serializer_class=BudgetSerializer
class GoalViewSet(OwnedViewSet): queryset=SavingsGoal.objects.all(); serializer_class=GoalSerializer
class DocumentViewSet(OwnedViewSet):
    queryset=FinancialDocument.objects.all(); serializer_class=DocumentSerializer; parser_classes=[MultiPartParser,FormParser]
    def create(self,request,*args,**kwargs):
        f=request.FILES.get('file')
        if not f: return Response({'detail':'Choose a PDF file.'},status=400)
        limit=int(os.getenv('MAX_UPLOAD_MB','10'))*1024*1024
        if f.size>limit: return Response({'detail':'File exceeds upload size limit.'},status=400)
        if not f.name.lower().endswith('.pdf'): return Response({'detail':'Only PDF files are supported.'},status=400)
        doc=FinancialDocument.objects.create(user=request.user,file=f,original_name=f.name)
        try:
            import fitz
            text='\n'.join(page.get_text() for page in fitz.open(doc.file.path))
            if not text.strip(): raise ValueError('No selectable text found. Scanned PDFs need OCR.')
            doc.extracted_text=text[:500000]; doc.status='ready'; doc.save(update_fields=['extracted_text','status'])
            from ai_assistant.rag import index_document
            index_document(doc)
        except Exception as e:
            doc.status='failed'; doc.save(update_fields=['status'])
            return Response({'detail':f'PDF processing failed: {str(e)}','document':DocumentSerializer(doc).data},status=400)
        return Response(DocumentSerializer(doc).data,status=201)
    def perform_destroy(self,instance):
        from ai_assistant.rag import delete_document
        delete_document(instance); instance.file.delete(save=False); instance.delete()
@api_view(['GET'])
def dashboard_view(request):
    month=request.query_params.get('month',date.today().strftime('%Y-%m'))
    qs=Transaction.objects.filter(user=request.user,date__startswith=month)
    income=qs.filter(kind='income').aggregate(v=Sum('amount'))['v'] or Decimal('0')
    expense=qs.filter(kind='expense').aggregate(v=Sum('amount'))['v'] or Decimal('0')
    categories=list(qs.filter(kind='expense').values('category').annotate(total=Sum('amount')).order_by('-total'))
    daily=list(qs.values('date','kind').annotate(total=Sum('amount')).order_by('date'))
    budgets=[]
    for b in Budget.objects.filter(user=request.user,month__startswith=month):
        spent=qs.filter(kind='expense',category=b.category).aggregate(v=Sum('amount'))['v'] or Decimal('0')
        budgets.append({'id':b.id,'category':b.category,'amount':b.amount,'spent':spent,'remaining':b.amount-spent})
    return Response({'month':month,'income':income,'expenses':expense,'balance':income-expense,'savings_rate':round(float((income-expense)/income*100),1) if income else 0,'categories':categories,'daily':daily,'budgets':budgets,'recent_transactions':TransactionSerializer(qs[:8],many=True).data,'goals':GoalSerializer(SavingsGoal.objects.filter(user=request.user),many=True).data})
@api_view(['GET'])
def monthly_report(request):
    month=request.query_params.get('month',date.today().strftime('%Y-%m'))
    qs=Transaction.objects.filter(user=request.user,date__startswith=month)
    response=HttpResponse(content_type='text/csv'); response['Content-Disposition']=f'attachment; filename="finance-report-{month}.csv"'
    writer=csv.writer(response); writer.writerow(['Date','Type','Title','Category','Amount','Notes'])
    for t in qs: writer.writerow([t.date,t.kind,t.title,t.category,t.amount,t.notes])
    return response
