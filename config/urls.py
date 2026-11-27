from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('tasks/', include('tasks.urls', namespace='tasks')),
    path('', RedirectView.as_view(pattern_name='tasks:list'), name='home'),
]