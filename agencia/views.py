from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.db import transaction
from django.contrib import messages
from django.utils import timezone
from .models import Experiencia, Reserva, Categoria
from .forms import FiltroCatalogoForm, ReservaForm
from .services import get_weather_for_experiencia

def inicio(request):
    ahora = timezone.now()
    limite = ahora + timezone.timedelta(days=14)
    experiencias = Experiencia.objects.filter(estado=Experiencia.Estado.PUBLICADO, fecha__gte=ahora, fecha__lte=limite).order_by("fecha")[:6]
    experiencias_con_clima = [{"experiencia": exp, "clima": get_weather_for_experiencia(exp)} for exp in experiencias]
    return render(request, "agencia/inicio.html", {"experiencias_con_clima": experiencias_con_clima})

def catalogo(request):
    form = FiltroCatalogoForm(request.GET or None)
    queryset = Experiencia.objects.filter(estado=Experiencia.Estado.PUBLICADO)
    
    if form.is_valid():
        data = form.cleaned_data
        if data.get("q"):
            queryset = queryset.filter(Q(nombre__icontains=data["q"]) | Q(ubicacion__icontains=data["q"]))
        if data.get("categoria"):
            queryset = queryset.filter(categorias=data["categoria"])
        if data.get("fecha_desde"):
            queryset = queryset.filter(fecha__date__gte=data["fecha_desde"])
        if data.get("fecha_hasta"):
            queryset = queryset.filter(fecha__date__lte=data["fecha_hasta"])
        if data.get("solo_disponibles"):
            queryset = [e for e in queryset if e.cupos_disponibles > 0]
            
    return render(request, "agencia/catalogo.html", {"experiencias": queryset, "form": form})

def detalle_experiencia(request, pk):
    experiencia = get_object_or_404(Experiencia, pk=pk, estado=Experiencia.Estado.PUBLICADO)
    clima = get_weather_for_experiencia(experiencia)
    reserva_propia = None
    if request.user.is_authenticated:
        reserva_propia = Reserva.objects.filter(cliente=request.user, experiencia=experiencia, estado=Reserva.Estado.ACTIVA).first()
    return render(request, "agencia/detalle.html", {"experiencia": experiencia, "clima": clima, "reserva_propia": reserva_propia})

@login_required
def reservar(request, experiencia_id):
    experiencia = get_object_or_404(Experiencia, pk=experiencia_id, estado=Experiencia.Estado.PUBLICADO)
    if Reserva.objects.filter(cliente=request.user, experiencia=experiencia, estado=Reserva.Estado.ACTIVA).exists():
        messages.warning(request, "Ya tienes una reserva activa para esta experiencia.")
        return redirect("detalle_experiencia", pk=experiencia.pk)

    if request.method == "POST":
        form = ReservaForm(request.POST, experiencia=experiencia, usuario=request.user)
        if form.is_valid():
            try:
                with transaction.atomic():
                    exp_bloqueada = Experiencia.objects.select_for_update().get(pk=experiencia.pk)
                    if form.cleaned_data["cantidad_participantes"] > exp_bloqueada.cupos_disponibles:
                        messages.error(request, "Los cupos se agotaron.")
                        return redirect("detalle_experiencia", pk=experiencia.pk)
                    form.save()
                messages.success(request, "¡Reserva confirmada!")
                return redirect("mis_reservas")
            except Exception:
                messages.error(request, "Error al procesar la reserva.")
    else:
        form = ReservaForm(experiencia=experiencia, usuario=request.user)
    return render(request, "agencia/reservar.html", {"experiencia": experiencia, "form": form})

@login_required
def mis_reservas(request):
    reservas = Reserva.objects.filter(cliente=request.user).select_related("experiencia")
    return render(request, "agencia/mis_reservas.html", {"reservas": reservas})

@login_required
def cancelar_reserva(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk, cliente=request.user, estado=Reserva.Estado.ACTIVA)
    if request.method == "POST":
        reserva.cancelar()
        messages.success(request, "Reserva cancelada. Cupos liberados.")
        return redirect("mis_reservas")
    return render(request, "agencia/confirmar_cancelacion.html", {"reserva": reserva})