"""
URL configuration for tamilnadu_blood_donation project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from dashboard import views as dashboard_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('api.urls')),
    path('', include('dashboard.urls')),
    path('home/', dashboard_views.home, name='home'),
    path('accounts/', include('accounts.urls')),
    path('donors/', include('donors.urls')),
    path('hospitals/', include('hospitals.urls')),
    path('requests/', include('blood_requests.urls')),
]

admin.site.site_header = 'Tamilnadu Blood Donation Administration'
admin.site.site_title = 'Tamilnadu Blood Donation Admin'
admin.site.index_title = 'Manage donors, hospitals, blood bank and requests'

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
