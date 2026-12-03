from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Experiencia, Reserva, Categoria

class FiltroCatalogoForm(forms.Form):
    q = forms.CharField(required=False, label="Buscar", widget=forms.TextInput(attrs={"placeholder": "Buscar..."}))
    categoria = forms.ModelChoiceField(required=False, queryset=Categoria.objects.all(), empty_label="Todas las categorías")
    fecha_desde = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    fecha_hasta = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    solo_disponibles = forms.BooleanField(required=False, label="Solo con cupos disponibles")

class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ["cantidad_participantes"]
        widgets = {
            "cantidad_participantes": forms.NumberInput(attrs={"min": 1, "class": "input-participantes"}),
        }

    def __init__(self, *args, experiencia=None, usuario=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.experiencia = experiencia
        self.usuario = usuario
        if experiencia:
            self.fields["cantidad_participantes"].widget.attrs["max"] = experiencia.cupos_disponibles

    def clean_cantidad_participantes(self):
        cantidad = self.cleaned_data.get("cantidad_participantes")
        if not cantidad or cantidad <= 0:
            raise ValidationError("Debe reservar al menos 1 participante.")
        if self.experiencia.estado != Experiencia.Estado.PUBLICADO:
            raise ValidationError("Experiencia no disponible.")
        if not self.experiencia.es_futura:
            raise ValidationError("La experiencia ya ocurrió.")
        cupos = self.experiencia.cupos_disponibles
        if cantidad > cupos:
            raise ValidationError(f"Solo hay {cupos} cupos disponibles.")
        return cantidad

    def save(self, commit=True):
        reserva = super().save(commit=False)
        reserva.cliente = self.usuario
        reserva.experiencia = self.experiencia
        reserva.precio_unitario = self.experiencia.precio_persona
        reserva.costo_total = reserva.precio_unitario * reserva.cantidad_participantes
        if commit:
            reserva.save()
        return reserva