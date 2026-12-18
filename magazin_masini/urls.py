from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from django.contrib.sitemaps import GenericSitemap
from django.contrib.sitemaps.views import sitemap

from app_magazin.models import Brand, Categorie, Model, Sediu, ServiciuAditional
from app_magazin.sitemaps import MasinaSitemap, PaginiStaticeSitemap


sitemaps = {
    "statice": PaginiStaticeSitemap,
    "masini": MasinaSitemap,
    "branduri": GenericSitemap(
        {"queryset": Brand.objects.all()}, priority=0.6, changefreq="monthly"
    ),
    "modele": GenericSitemap(
        {"queryset": Model.objects.order_by("id")}, priority=0.6, changefreq="monthly"
    ),
    "categorii": GenericSitemap(
        {"queryset": Categorie.objects.all()}, priority=0.6, changefreq="monthly"
    ),
    "sedii": GenericSitemap(
        {"queryset": Sediu.objects.all()}, priority=0.6, changefreq="yearly"
    ),
    "servicii": GenericSitemap(
        {"queryset": ServiciuAditional.objects.all()}, priority=0.5, changefreq="monthly"
    ),
}
urlpatterns = [
    path("admin/", admin.site.urls),
    path("app_magazin/", include("app_magazin.urls")),
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": sitemaps},
        name="django.contrib.sitemaps.views.sitemap",
    ),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
handler403 = "app_magazin.views.eroare_403"