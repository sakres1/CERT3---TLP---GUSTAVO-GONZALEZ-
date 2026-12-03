from django.contrib import admin
from django.utils.html import format_html
from .models import Categoria, Experiencia, Reserva

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "slug")
    search_fields = ("nombre",)
    prepopulated_fields = {"slug": ("nombre",)}

@admin.register(Experiencia)
class ExperienciaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "fecha", "ubicacion", "precio_persona", "capacidad_maxima", "estado")
    list_filter = ("estado", "fecha", "categorias")
    search_fields = ("nombre", "ubicacion")
    list_editable = ("estado",)
    filter_horizontal = ("categorias",)

@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente", "experiencia", "cantidad_participantes", "costo_total", "estado")
    list_filter = ("estado",)
    search_fields = ("cliente__username", "experiencia__nombre")
    readonly_fields = ("cliente", "experiencia", "cantidad_participantes", "precio_unitario", "costo_total")
    list_editable = ("estado",)