from django.contrib import admin
from django.urls import path
from todos.views import admin_stats

urlpatterns = [
    path('admin/stats/', admin_stats, name='admin_stats'),
    path('admin/', admin.site.urls),
]