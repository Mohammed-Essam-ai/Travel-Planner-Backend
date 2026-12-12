
import requests

from django.http import HttpResponse, JsonResponse
from rest_framework.decorators import api_view


FASTAPI_BASE_URL = "https://travel-planner-ai-production-090b1654.up.railway.app"


def proxy_request(endpoint, data=None):
    url = f"{FASTAPI_BASE_URL}{endpoint}"
    response = requests.get(url,timeout=60)
    return HttpResponse(
            content=response.content,
            status=response.status_code,
            content_type=response.headers.get(
                "Content-Type",
                "application/json"
            )
        )


# 2. ALL ANALYSIS
@api_view(["GET"])
def get_all_analysis(request):
    return proxy_request(endpoint="/analysis/")


# 3. DESTINATION ANALYSIS
@api_view(["GET"])
def get_destination_analysis(request):

    return proxy_request(endpoint="/analysis/destinations/")

# 4. ATTRACTION ANALYSIS
@api_view(["GET"])
def get_attraction_analysis(request):
    return proxy_request(endpoint="/analysis/attractions/")


# 5. SEASONALITY ANALYSIS
@api_view(["GET"])
def get_seasonality_analysis(request):

    return proxy_request(endpoint="/analysis/seasonality/")


# 6. FORECAST ANALYSIS
@api_view(["GET"])
def get_forecast_analysis(request):
    return proxy_request(endpoint="/analysis/forecast/")
