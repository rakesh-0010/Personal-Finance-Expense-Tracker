from django.db import models
from django.contrib.auth.models import User
class ChatMessage(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='finance_chat')
    role=models.CharField(max_length=10,choices=[('user','User'),('assistant','Assistant')])
    content=models.TextField()
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['created_at']
