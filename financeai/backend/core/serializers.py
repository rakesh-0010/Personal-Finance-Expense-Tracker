from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile
class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,min_length=8)
    class Meta: model=User; fields=['id','username','email','password','first_name','last_name']
    def create(self,validated_data):
        user=User.objects.create_user(**validated_data); Profile.objects.create(user=user); return user
class ProfileSerializer(serializers.ModelSerializer):
    username=serializers.CharField(source='user.username',read_only=True)
    email=serializers.EmailField(source='user.email')
    first_name=serializers.CharField(source='user.first_name',required=False,allow_blank=True)
    last_name=serializers.CharField(source='user.last_name',required=False,allow_blank=True)
    class Meta: model=Profile; fields=['username','email','first_name','last_name','currency','monthly_income_target']
    def update(self,instance,validated_data):
        user_data=validated_data.pop('user',{})
        for k,v in user_data.items(): setattr(instance.user,k,v)
        instance.user.save(); return super().update(instance,validated_data)
