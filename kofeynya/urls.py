"""
URL configuration for kofeynya project.
"""
from django.contrib import admin
from django.urls import path, include

admin.site.site_header = "★ Trace Admin"
admin.site.site_title = "Администрация"
admin.site.index_title = "Добро пожаловать!"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
]
