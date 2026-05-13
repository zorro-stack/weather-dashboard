from django.db import models

class WeatherCache(models.Model):
    city_name = models.CharField(max_length=100, unique=True, db_index=True)
    weather_data = models.JSONField()
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.city_name