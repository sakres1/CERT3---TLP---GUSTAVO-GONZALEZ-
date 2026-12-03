from django import template
from agencia.services import get_weather_for_experiencia

register = template.Library()

@register.inclusion_tag("agencia/includes/weather_badge.html")
def weather_badge(experiencia):
    clima = get_weather_for_experiencia(experiencia)
    return {"clima": clima}