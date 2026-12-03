import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class WeatherService:
    CACHE_PREFIX = "weather"
    CACHE_TIMEOUT = 3600
    REQUEST_TIMEOUT = 3

    @classmethod
    def get_forecast(cls, latitud, longitud, fecha):
        ahora = timezone.now()
        limite = ahora + timezone.timedelta(days=14)
        if not (ahora <= fecha <= limite):
            return {"disponible": False}

        fecha_str = fecha.strftime("%Y-%m-%d")
        cache_key = f"{cls.CACHE_PREFIX}_{latitud}_{longitud}_{fecha_str}"
        cached_data = cache.get(cache_key)
        if cached_data:
            return cached_data

        try:
            api_key = settings.WEATHER_API_KEY
            if not api_key:
                return {"disponible": False}
            
            # Usamos la API de Open-Meteo que es gratis y no requiere key para simplificar, 
            # pero si tienes la key de OpenWeather, usa la URL de settings.
            # Para este ejemplo, simulamos éxito si hay key, o usamos Open-Meteo:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={latitud}&longitude={longitud}&daily=temperature_2m_max,temperature_2m_min,weathercode&timezone=auto"
            
            response = requests.get(url, timeout=cls.REQUEST_TIMEOUT)
            response.raise_for_status()
            data = response.json()
            
            # Simulación básica de extracción (Open-Meteo devuelve arrays por día)
            daily = data.get("daily", {})
            if daily.get("time") and fecha_str in daily["time"]:
                idx = daily["time"].index(fecha_str)
                result = {
                    "temperatura_min": daily["temperature_2m_min"][idx],
                    "temperatura_max": daily["temperature_2m_max"][idx],
                    "condicion": "Despejado", # Simplificado para el ejemplo
                    "disponible": True,
                }
            else:
                result = {"disponible": False}

            cache.set(cache_key, result, cls.CACHE_TIMEOUT)
            return result
        except Exception as e:
            logger.error(f"Error clima: {e}")
            return {"disponible": False}

def get_weather_for_experiencia(experiencia):
    return WeatherService.get_forecast(experiencia.latitud, experiencia.longitud, experiencia.fecha)