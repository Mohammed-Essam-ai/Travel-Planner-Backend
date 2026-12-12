from django.urls import path
from .views import *


urlpatterns = [
    path("/",views.get_all_analysis,name="all_analysis"),
    path("destinations/",get_destination_analysis,name="destination_analysis"),
    path("attractions/",get_attraction_analysis,name="attraction_analysis"),
    path("seasonality/",get_seasonality_analysis,name="seasonality_analysis"),
    path("forecast/",get_forecast_analysis,name="forecast_analysis"),
]
