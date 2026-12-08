from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import ChatMessage
from .services import financial_context,ask_llm
@api_view(['GET'])
def history(request):
    rows=ChatMessage.objects.filter(user=request.user).order_by('-created_at')[:60]
    return Response([{'role':m.role,'content':m.content,'created_at':m.created_at} for m in reversed(rows)])
@api_view(['POST'])
def chat(request):
    question=str(request.data.get('message','')).strip()
    if not question: return Response({'detail':'Enter a question.'},status=400)
    if len(question)>2000: return Response({'detail':'Question is too long.'},status=400)
    ChatMessage.objects.create(user=request.user,role='user',content=question)
    try:
        context=financial_context(request.user,question)
        answer=ask_llm(f'USER QUESTION:\n{question}\n\nAUTHORIZED USER DATA AND RETRIEVED CONTEXT:\n{context}')
    except Exception as e:
        answer=f"The AI service is unavailable: {str(e)}. Check the server's provider configuration."
    ChatMessage.objects.create(user=request.user,role='assistant',content=answer)
    return Response({'answer':answer})
