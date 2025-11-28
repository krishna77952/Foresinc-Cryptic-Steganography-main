from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    
    # API endpoints for frontend
    path('api/register', views.api_register, name='api_register'),
    path('api/login', views.api_login, name='api_login'),
    path('api/logout', views.api_logout, name='api_logout'),
    path('api/user', views.api_user, name='api_user'),
    path('api/encrypt/', views.api_encrypt, name='api_encrypt'),
    path('api/decrypt/', views.api_decrypt, name='api_decrypt'),
    path('api/logs/', views.api_logs, name='api_logs'),
    path('api/watermark/', views.api_watermark, name='api_watermark'),
    path('api/watermark/batch/', views.api_watermark_batch, name='api_watermark_batch'),
    path('api/presets/', views.api_presets_list, name='api_presets_list'),
    path('api/presets/save/', views.api_presets_save, name='api_presets_save'),
]

