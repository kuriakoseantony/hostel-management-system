from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('allotment/', include('allotment.urls')),
    path('complaints/', include('complaints.urls')),
    path('leave/', include('leave.urls')),
    path('security/', include('security.urls')),
    path('mess/', include('mess.urls')),
    path('billing/', include('billing.urls')),
    path('notifications/', include('notifications.urls')),
    path('inspections/', include('inspections.urls')),
    path('notices/', include('notices.urls')),
    path('inventory/', include('inventory.urls')),
    path('reports/', include('reports.urls')),
    path('analytics/', include('dashboard.urls')),
    path('hostels/', include('hostels.urls')),
    path('', include('accounts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
