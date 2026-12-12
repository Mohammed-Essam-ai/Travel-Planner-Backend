
from django.urls import path

from . import views


urlpatterns = [


    path(
        "analysis/",
        views.get_all_analysis,
        name="all_analysis"
    ),

    path(
        "analysis/destinations/",
        views.get_destination_analysis,
        name="destination_analysis"
    ),

    path(
        "analysis/attractions/",
        views.get_attraction_analysis,
        name="attraction_analysis"
    ),

    path(
        "analysis/seasonality/",
        views.get_seasonality_analysis,
        name="seasonality_analysis"
    ),

    path(
        "analysis/forecast/",
        views.get_forecast_analysis,
        name="forecast_analysis"
    ),

]
