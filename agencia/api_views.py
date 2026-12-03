from rest_framework import generics
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from .models import Experiencia, Categoria
from .serializers import ExperienciaSerializer, CategoriaSerializer

class ExperienciaListView(generics.ListAPIView):
    serializer_class = ExperienciaSerializer
    permission_classes = [AllowAny]
    http_method_names = ["get"]

    def get_queryset(self):
        qs = Experiencia.objects.filter(estado=Experiencia.Estado.PUBLICADO)
        cat = self.request.query_params.get("categoria")
        if cat:
            qs = qs.filter(categorias__id=cat)
        return qs.order_by("fecha")

class ExperienciaDetailView(generics.RetrieveAPIView):
    serializer_class = ExperienciaSerializer
    permission_classes = [AllowAny]
    http_method_names = ["get"]

    def get_queryset(self):
        return Experiencia.objects.filter(estado=Experiencia.Estado.PUBLICADO)

class CategoriaListView(generics.ListAPIView):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [AllowAny]
    http_method_names = ["get"]