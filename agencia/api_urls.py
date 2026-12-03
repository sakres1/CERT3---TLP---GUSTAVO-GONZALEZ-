from django.urls import path
from .api_views import ExperienciaListView, ExperienciaDetailView, CategoriaListView

urlpatterns = [
    path("experiencias/", ExperienciaListView.as_view(), name="api_experiencias_lista"),
    path("experiencias/<int:pk>/", ExperienciaDetailView.as_view(), name="api_experiencia_detalle"),
    path("categorias/", CategoriaListView.as_view(), name="api_categorias_lista"),
]