from django.shortcuts import render
from django.http.response import JsonResponse 
from .models import *
from .serializers import *
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import FavouritePlace
from .serializers import FavouritePlaceSerializer
from django.http import HttpResponse
from .recommendations.gemini_service import generate_trip
import requests
from .recommendations.get_image import get_place_image
from rest_framework.generics import ListAPIView
from .pagination import PlacePagination


class PlaceListView(ListAPIView):
    serializer_class = PlaceSerializer
    pagination_class = PlacePagination
    def get_queryset(self):
        queryset = Place.objects.all()
        interest_id = self.request.query_params.get('interest')
        if interest_id:
            queryset = queryset.filter(interests__id=interest_id)
        return queryset.distinct()


class TopPlaceListView(ListAPIView):
    serializer_class = PlaceSerializer
    pagination_class = PlacePagination
    def get_queryset(self):
        queryset = Place.objects.all().order_by('-rating')


def home(request):
    return HttpResponse("Travel Planner API is running successfully!")


@api_view(['GET'])
def get_interests(request):
    interests=Interest.objects.all()
    serializer=InterestSerializer(interests,many=True)
    return Response(serializer.data)

@api_view(['GET'])
def get_options(request):
    transportations=TransportationSerializer(Transportation.objects.all())
    budgets=BudgetSerializer(Budget.objects.all())
    tripTypes=TripTypeSerializer(TripType.objects.all())
    interests=InterestSerializer(Interest.objects.all())
    data={
        'transportations':transportations.data,
        'budgets':budgets.data,
        'tripTypes':tripTypes.data,
        'interests':interests.data
    }
    return Response(data,many=True,statu=200)


@api_view(['GET'])
def get_place(request, place_id):
    place = Place.objects.get(id=place_id)
    serializer = PlaceSerializer(place)
    return Response(serializer.data, status=200)


@api_view(['GET'])
def get_countries(request):
    places = Place.objects.all()
    countries = set()
    for place in places:
        countries.add(place.country)
    return Response({'countries': list(countries)})


@api_view(['GET', 'POST', 'DELETE'])
def favourite_places(request, place_id=None):
    if not request.user.is_authenticated:
        return Response({'detail': 'Authentication credentials were not provided.'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'GET':
        favourites = FavouritePlace.objects.filter(user=request.user).select_related('place')
        return Response(FavouritePlaceSerializer(favourites, many=True).data, status=status.HTTP_200_OK)

    place = get_object_or_404(Place, id=place_id)
    if request.method == 'POST':
        favourite, created = FavouritePlace.objects.get_or_create(user=request.user, place=place)
        return Response(
            FavouritePlaceSerializer(favourite).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    deleted, _ = FavouritePlace.objects.filter(user=request.user, place=place).delete()
    if not deleted:
        return Response({'detail': 'Place is not in favourites.'}, status=status.HTTP_404_NOT_FOUND)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
def get_recommendations(request):
    country = request.data.get('country')
    interests = request.data.get('interests')
    transportation = request.data.get('transportation')
    budget_level = request.data.get('budget_level')
    trip_type = request.data.get('trip_type')
    url='https://travel-planner-ai-production-090b1654.up.railway.app/recommendations/'
    model_data={
        'country':country,
        'mode':trip_type,
        'type':interests
    }
    user_data={
        'transportation':transportation,
        'budget_level':budget_level,
        'country':country,
        'interests':interests,
        'trip_type':trip_type
    }
    response=requests.post(url,json=model_data)
    result=response.json()
    recommendations=result['recommendations']
    available_places=[]
    for index,recommendation in enumerate(recommendations):
        place=Place.objects.get(id=recommendation['attraction_id'])
        place_url=get_place_image(place.name,place.address)
        available_places.append({
            "rank":index+1 ,
            "place_id": place.id,
            "name": place.name,
            "rating": recommendation['rating'],
            "tags": interests,
            'image_url':place_url
        })
    trip=generate_trip(user_data,available_places)
    return Response(trip)    