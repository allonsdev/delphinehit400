from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Customize Admin Site Details
admin.site.site_header = "Smart Pig Farming"
admin.site.site_title = "Smart Pig Farming"
admin.site.index_title = "Smart Pig Farming"



urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('farming.urls')),  # Replace with your app's name
]


# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

