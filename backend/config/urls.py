from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static
from core.views import csrf_token_view
urlpatterns=[
 path('admin/',admin.site.urls), path('api/csrf/',csrf_token_view),
 path('api/',include('core.urls')), path('api/',include('finance.urls')), path('api/assistant/',include('ai_assistant.urls')),
 path('login/',TemplateView.as_view(template_name='login.html'),name='login'),
 path('',TemplateView.as_view(template_name='dashboard.html'),name='dashboard'),
]
if settings.DEBUG: urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
