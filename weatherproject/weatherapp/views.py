from django.shortcuts import render
import datetime
from .services import get_weather
from .models import WeatherCache # You must import the model

#api key loader
import os
from dotenv import load_dotenv

load_dotenv()
#inject key dynamically
api_key = os.environ.get('WEATHER_API_KEY')
   # Example request:
   # url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}"


def index(request):
    context = {}
    
    # 1. Handle the new search if a POST request comes in
    if request.method == "POST":
        city = request.POST.get("city")
        if city:
            weather_data = get_weather(city)
            
            if "error" in weather_data:
                context["error"] = weather_data["error"]
            else:
                try:
                    # 1. Current Conditions (What you already have + Feels Like)
                    current = weather_data["currentConditions"]
                    context["city"] = weather_data.get("resolvedAddress")
                    context["temp"] = current["temp"]
                    context["conditions"] = current["conditions"]
                    
                    # Details Grid
                    context["aqi"] = current.get("aqius", "No Data")
                    context["humidity"] = current.get("humidity", "N/A")
                    context["wind_speed"] = current.get("windspeed", "N/A")
                    context["uv_index"] = current.get("uvindex", "N/A")

                    # 2. Hourly Forecast (Next 12-24 hours)
                    # Grabbing the hours array from today's forecast
                    today_hours = weather_data["days"][0].get("hours", [])
                    # Find the current hour to slice the array so we don't show past hours
                    current_hour = datetime.datetime.now().hour
                    context["hourly_forecast"] = today_hours[current_hour:current_hour+12]

                    # 3. 7-Day Outlook
                    # Slice the days array to get tomorrow through the next 7 days
                    context["daily_forecast"] = weather_data["days"][1:8]

                    daily_data = weather_data["days"][1:8]
                    for day in daily_data:
                        # Convert the string 'YYYY-MM-DD' into a real Python date object
                        day['parsed_date'] = datetime.datetime.strptime(day['datetime'], '%Y-%m-%d').date()
                    
                    context["daily_forecast"] = daily_data

                    # dynamic bg based on conditions
                    # Extract raw condition and normalize it for matching
                    raw_condition = current["conditions"].lower()
                    
                    # Map conditions to CSS theme classes
                    if "rain" in raw_condition or "drizzle" in raw_condition or "storm" in raw_condition:
                        context["theme_class"] = "theme-rain"
                    elif "cloud" in raw_condition or "overcast" in raw_condition:
                        context["theme_class"] = "theme-cloudy"
                    elif "clear" in raw_condition or "sun" in raw_condition:
                        context["theme_class"] = "theme-clear"
                    elif "snow" in raw_condition or "ice" in raw_condition:
                        context["theme_class"] = "theme-snow"
                    else:
                        context["theme_class"] = "theme-default"

                except (KeyError, IndexError):
                    context["error"] = "Unexpected data format received from API."

    # 2. Query the database for the 6 most recent searches
    # order_by('-last_updated') sorts by newest first
    # [:6] strictly limits the SQL query to 6 records
    recent_searches = WeatherCache.objects.all().order_by('-last_updated')[:6]
    
    # 3. Add the historical data to the context payload
    context["recent_searches"] = recent_searches

    return render(request, "weatherapp/index.html", context)