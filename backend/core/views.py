from django.contrib.auth import authenticate,login,logout
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .serializers import RegisterSerializer,ProfileSerializer
from .models import Profile
@ensure_csrf_cookie
def csrf_token_view(request): return JsonResponse({'csrfToken':get_token(request)})
@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    s=RegisterSerializer(data=request.data)
    if s.is_valid():
        user=s.save(); login(request,user); return Response({'user':{'id':user.id,'username':user.username}},status=201)
    return Response(s.errors,status=400)
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    user=authenticate(request,username=request.data.get('username',''),password=request.data.get('password',''))
    if not user: return Response({'detail':'Invalid username or password.'},status=400)
    login(request,user); return Response({'user':{'id':user.id,'username':user.username}})
@api_view(['POST'])
def logout_view(request): logout(request); return Response({'detail':'Logged out.'})
@api_view(['GET','PATCH'])
def profile_view(request):
    profile,_=Profile.objects.get_or_create(user=request.user)
    s=ProfileSerializer(profile,data=request.data,partial=True) if request.method=='PATCH' else ProfileSerializer(profile)
    if request.method=='PATCH' and not s.is_valid(): return Response(s.errors,status=400)
    if request.method=='PATCH': s.save()
    return Response(s.data)
