from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Admin panelini o'zbek tiliga moslash
admin.site.site_header = "🏗️ IJARA TIZIMI BOSHQRUV PANELI"
admin.site.site_title = "Ijara Boshqaruvi"
admin.site.index_title = "Boshqaruv bo'limlariga xush kelibsiz"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('rentals.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)