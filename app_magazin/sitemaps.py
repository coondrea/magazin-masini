from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Masina


class PaginiStaticeSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        return [
            "index",
            "info",
            "despre",
            "istoric",
            "produse",
            "servicii",
            "categorii",
            "contact",
            "cos_virtual",
            "inregistrare",
            "login",
        ]

    def location(self, item):
        return reverse(item)


class MasinaSitemap(Sitemap):
    changefreq = "weekly"

    def items(self):
        return Masina.objects.all()

    def lastmod(self, obj):
        return obj.data_adaugare

    def priority(self, obj):
        return 0.8 if obj.disponibila else 0.3