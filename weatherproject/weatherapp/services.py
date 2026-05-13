import requests
from django.utils import timezone
from datetime import timedelta
from .models import WeatherCache

API_KEY = "8YE3F3LT4W2TSDPDKJCTG4VVR"

def get_weather(city_name):
    city_lower = city_name.lower().strip()
    
    # 1. Check Database Cache
    cached = WeatherCache.objects.filter(city_name=city_lower).first()
    if cached and timezone.now() - cached.last_updated < timedelta(minutes=15):
        return cached.weather_data
        
    # 2. Fetch from API if cache is missing or stale
    
    # We are adding &elements=%2Baqius to request the AQI data alongside the defaults
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{city_lower}?unitGroup=metric&elements=%2Baqius&key={API_KEY}"
    
    try:
        response = requests.get(url, timeout=5) # 5 second timeout to prevent hanging
        response.raise_for_status()
        data = response.json()
        
        # 3. Save to Database
        WeatherCache.objects.update_or_create(
            city_name=city_lower,
            defaults={'weather_data': data}
        )
        return data
        
    except requests.exceptions.RequestException:
        return {"error": "Weather service unavailable or city not found."}