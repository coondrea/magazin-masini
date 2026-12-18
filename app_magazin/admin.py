from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
import csv

from django.http import HttpResponse

from .models import (
    Brand,
    Categorie,
    Fotografie,
    Masina,
    Model,
    Sediu,
    ServiciuAditional,
    Angajat,
    Comanda, 
    ComandaMasina, 
    Departament, 
    Favorite, 
    Profil, 
    Review, 
    Utilizator, 
    Voucher
)



class MasinaAdmin(admin.ModelAdmin):
    list_display = (
        "model",
        "categorie",
        "an_fabricatie",
        "pret_formatat",
        "sediu__oras",
        "sediu__telefon",
        "combustibil",
        "stare_colorata",
        "disponibila",
    )
    search_fields = ("model__nume", "sediu__oras")
    search_help_text = "Caută după numele modelului (ex. Golf) sau după orașul sediului."
    ordering = ("-pret",)
    list_filter = ("combustibil", "stare", "disponibila", "categorie")
    list_per_page = 5
    fieldsets = (
        ("Identificare", {
            "fields": ("model", "categorie", "sediu"),
        }),
        ("Specificații tehnice", {
            "fields": (("an_fabricatie", "combustibil"), ("cutie_viteze", "stare")),
        }),
        ("Preț și disponibilitate", {
            "fields": (("pret", "disponibila"), "data_adaugare"),
        }),
        ("Informații suplimentare (opționale)", {
            "fields": ("kilometraj", "optionale", "servicii"),
            "classes": ("collapse",),
            "description": "Aceste câmpuri pot rămâne goale.",
        }),
    )
    actions = ["export_csv_masini", "marcheaza_indisponibile"]

    @admin.display(description="Stare", ordering="stare")
    def stare_colorata(self, obj):
        culori = {
            "noua": "green",
            "second_hand": "darkorange",
            "reconditionata": "royalblue",
        }
        return format_html(
            '<b style="color: {};">{}</b>',
            culori.get(obj.stare, "black"),
            obj.get_stare_display(),
        )

    @admin.display(description="Preț", ordering="pret", empty_value="fără preț")
    def pret_formatat(self, obj):
        return format_html("<i>{} €</i>", f"{obj.pret:.2f}")
    
    @admin.action(description="Exportă mașinile selectate în format CSV")
    def export_csv_masini(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="masini.csv"'
        response.write("\ufeff")
        writer = csv.writer(response)
        writer.writerow(
            ["Model", "Categorie", "An", "Km", "Preț (€)", "Combustibil", "Stare", "Oraș"]
        )
        for masina in queryset.select_related("model__brand", "categorie", "sediu"):
            writer.writerow([
                str(masina.model),
                masina.categorie.nume,
                masina.an_fabricatie,
                masina.kilometraj,
                masina.pret,
                masina.get_combustibil_display(),
                masina.get_stare_display(),
                masina.sediu.oras,
            ])
        return response

    @admin.action(description="Marchează mașinile selectate ca indisponibile")
    def marcheaza_indisponibile(self, request, queryset):
        nr = queryset.update(disponibila=False)
        self.message_user(request, f"{nr} mașini au fost marcate ca indisponibile.")


class BrandAdmin(admin.ModelAdmin):
    search_fields = ("^nume", "tara_origine")
    search_help_text = "Caută după începutul numelui mărcii sau după țara de origine."


class ModelAdmin(admin.ModelAdmin):
    search_fields = ("nume", "generatie")
    search_help_text = "Caută după numele modelului sau după generație (ex. Mk7)."


class CategorieAdmin(admin.ModelAdmin):
    search_fields = ("nume", "descriere")
    search_help_text = "Caută în numele și în descrierea categoriei."


class SediuAdmin(admin.ModelAdmin):
    search_fields = ("denumire", "^oras")
    search_help_text = "Caută după denumirea sediului sau după începutul numelui orașului."


class ServiciuAditionalAdmin(admin.ModelAdmin):
    search_fields = ("denumire", "descriere")
    search_help_text = "Caută în denumirea și în descrierea serviciului."


class FotografieAdmin(admin.ModelAdmin):
    search_fields = ("text_alternativ", "masina__model__nume")
    search_help_text = "Caută în textul alternativ sau după modelul mașinii din poză."

admin.site.register(Masina, MasinaAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(Model, ModelAdmin)
admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Sediu, SediuAdmin)
admin.site.register(ServiciuAditional, ServiciuAditionalAdmin)
admin.site.register(Fotografie, FotografieAdmin)

class UtilizatorAdmin(UserAdmin):
    list_display = UserAdmin.list_display + ("email_confirmat",)
    list_filter = UserAdmin.list_filter + ("email_confirmat",)
    fieldsets = UserAdmin.fieldsets + (
        ("Preferințe", {"fields": ("newsletter",)}),
        ("Confirmare e-mail", {"fields": ("email_confirmat", "cod", "cod_generat_la")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Date suplimentare", {"fields": ("email", "newsletter")}),
    )


admin.site.register(Utilizator, UtilizatorAdmin)
admin.site.register(Profil)
admin.site.register(Departament)
admin.site.register(Angajat)
admin.site.register(Voucher)
admin.site.register(Comanda)
admin.site.register(ComandaMasina)
admin.site.register(Review)
admin.site.register(Favorite)

admin.site.site_header = "Magazin Mașini - Administrare"
admin.site.site_title = "Admin Magazin Mașini"
admin.site.index_title = "Bine ai venit în panoul de administrare al magazinului"
admin.site.site_url = "/app_magazin/"