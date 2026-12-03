from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    icono = models.CharField(max_length=50, blank=True)

    class Meta:
        verbose_name_plural = "Categorías"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre

class Experiencia(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = "BORRADOR", "Borrador"
        PUBLICADO = "PUBLICADO", "Publicado"
        CANCELADO = "CANCELADO", "Cancelado"

    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    categorias = models.ManyToManyField(Categoria, related_name="experiencias")
    ubicacion = models.CharField(max_length=255)
    latitud = models.DecimalField(max_digits=9, decimal_places=6)
    longitud = models.DecimalField(max_digits=9, decimal_places=6)
    imagen = models.ImageField(upload_to="experiencias/%Y/%m/")
    fecha = models.DateTimeField()
    duracion = models.DurationField()
    precio_persona = models.DecimalField(max_digits=10, decimal_places=2)
    capacidad_maxima = models.PositiveIntegerField()
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.BORRADOR)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["fecha"]

    def __str__(self):
        return f"{self.nombre} - {self.fecha.strftime('%d/%m/%Y %H:%M')}"

    @property
    def cupos_disponibles(self):
        from django.db.models import Sum
        total_reservado = (
            self.reservas
            .filter(estado=Reserva.Estado.ACTIVA)
            .aggregate(total=Sum("cantidad_participantes"))
            .get("total") or 0
        )
        return max(0, self.capacidad_maxima - total_reservado)

    @property
    def es_futura(self):
        return self.fecha > timezone.now()

class Reserva(models.Model):
    class Estado(models.TextChoices):
        ACTIVA = "ACTIVA", "Activa"
        CANCELADA = "CANCELADA", "Cancelada"

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reservas")
    experiencia = models.ForeignKey(Experiencia, on_delete=models.PROTECT, related_name="reservas")
    cantidad_participantes = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    costo_total = models.DecimalField(max_digits=12, decimal_places=2)
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.ACTIVA)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-creado_en"]

    def __str__(self):
        return f"Reserva #{self.pk} - {self.cliente.username}"

    def clean(self):
        super().clean()
        if self.cantidad_participantes <= 0:
            raise ValidationError({"cantidad_participantes": "Debe reservar al menos 1 participante."})
        if self.experiencia.estado != Experiencia.Estado.PUBLICADO:
            raise ValidationError({"experiencia": "Solo se pueden reservar experiencias publicadas."})
        if not self.experiencia.es_futura:
            raise ValidationError({"experiencia": "No se pueden reservar experiencias ya ocurridas."})

    def save(self, *args, **kwargs):
        if not self.precio_unitario:
            self.precio_unitario = self.experiencia.precio_persona
        self.costo_total = self.precio_unitario * self.cantidad_participantes
        super().save(*args, **kwargs)

    def cancelar(self):
        self.estado = self.Estado.CANCELADA
        self.save(update_fields=["estado", "actualizado_en"])