from django.shortcuts import render
from django.http.response import JsonResponse 
from .models import *
from .serializers import *
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view ,permission_classes
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import FavouritePlace
from .serializers import FavouritePlaceSerializer
from django.http import HttpResponse
from .recommendations.gemini_service import generate_trip
import requests
from rest_framework.generics import ListAPIView
from .pagination import PlacePagination
import math
from decimal import Decimal
from rest_framework.permissions import IsAuthenticated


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
        interest_id = self.request.query_params.get('interest')
        if interest_id:
            queryset = queryset.filter(interests__id=interest_id)
        return queryset.distinct()




def home(request):
    return HttpResponse("Travel Planner API is running successfully!")


@api_view(['GET'])
def get_interests(request):
    interests=Interest.objects.all()
    serializer=InterestSerializer(interests,many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_options(request):
    transportations = TransportationSerializer(Transportation.objects.all(),many=True)
    budgets = BudgetSerializer(Budget.objects.all(),many=True)
    tripTypes = TripTypeSerializer(TripType.objects.all(),many=True)
    interests = InterestSerializer(Interest.objects.all(),many=True)
    data = {
        'transportations': transportations.data,
        'budgets': budgets.data,
        'tripTypes': tripTypes.data,
        'interests': interests.data
    }
    return Response(data, status=200)



@api_view(['GET'])
def get_place(request, place_id):
    place = get_object_or_404(Place, id=place_id)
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


@api_view(["GET", "POST"])
def place_feedback(request, place_id):
    place = get_object_or_404(Place, id=place_id)

    if request.method == "GET":
        feedback = Feedback.objects.filter(place=place).select_related("user")
        return Response(FeedbackSerializer(feedback, many=True).data, status=status.HTTP_200_OK)

    if not request.user.is_authenticated:
        return Response(
            {"detail": "Authentication credentials were not provided."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    serializer = FeedbackSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(user=request.user, place=place)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




@api_view(['POST'])
def get_recommendations(request):
    country = request.data.get('country')
    interests = request.data.get('interests')
    transportation = request.data.get('transportation')
    budget_level = request.data.get('budget_level')
    trip_type = request.data.get('trip_type')
    days=request.data.get('days')
    url='https://travel-planner-ai-production-090b1654.up.railway.app/recommendations/'
    model_data={
        'country':country,
        'mode':trip_type,
        'type':interests,
        'top_n':days*4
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
    count=result['count']
    available_places=[]
    for index,recommendation in enumerate(recommendations):
        place=Place.objects.get(id=recommendation['attraction_id'])
        available_places.append({
            "rank":index+1,
            "place_id": place.id,
            "name": place.name,
            "ai_rating": recommendation['rating'],
            "tags": interests,
            'image_url':place.image_url,
            'rating':place.rating,
            'address':place.address
        })
    places_per_day = math.ceil(len(available_places) / days)

    itinerary = []

    for day in range(days):
        start = day * places_per_day
        end = start + places_per_day

        itinerary.append({
            "day": day + 1,
            "places": available_places[start:end]
        })

    return Response({
        "days": days,
        "count": len(available_places),
        "itinerary": itinerary
    })   


@api_view(['POST'])
def make_trip(request):

    tour_guide_id = request.data.get('tour_guide_id')
    days_data = request.data.get('days')

    if not isinstance(days_data, list) or not days_data:
        return Response(
            {'error': 'days must be a non-empty list'},
            status=status.HTTP_400_BAD_REQUEST
        )

    all_place_ids = []

    for day_data in days_data:
        all_place_ids.extend(day_data.get('place_ids', []))

    places_dict = Place.objects.in_bulk(all_place_ids)

    missing_ids = set(all_place_ids) - set(places_dict.keys())

    if missing_ids:
        return Response(
            {'error': f'Places not found: {list(missing_ids)}'},
            status=status.HTTP_400_BAD_REQUEST
        )

    hotel_cost = 0
    activities_cost = 0
    transport_cost = 0
    total_cost = 0

    itinerary = []

    for day_data in days_data:

        daily_places = []

        for place_id in day_data.get('place_ids', []):

            place = places_dict[place_id]

            hotel_cost += place.hotel
            activities_cost += place.activities
            transport_cost += place.transport
            total_cost += place.total_cost

            daily_places.append({
                'place_id': place.id,
                'name': place.name,
                'image_url': place.image_url,
                'address': place.address,
                'rating': place.rating,
            })

        itinerary.append({
            'day': day_data.get('day'),
            'places': daily_places
        })

    return Response({
        'tour_guide_id': tour_guide_id,
        'itinerary': itinerary,
        'trip_cost': {
            'hotel': hotel_cost,
            'activities': activities_cost,
            'transport': transport_cost,
            'total': total_cost
        }
    })





@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_trip(request):
    tour_guide_id = request.data.get('tour_guide_id')
    days_data = request.data.get('days')
    if not days_data or not isinstance(days_data, list) :
        return Response(
            {'error': 'days must be a non-empty list'},
            status=status.HTTP_400_BAD_REQUEST
        )
    all_place_ids = []
    for day_data in days_data:
        if not isinstance(day_data, dict):
            return Response(
                {'error': 'Each day must be an object'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not isinstance(place_ids, list):
            return Response(
                {'error': 'place_ids must be a list'},
                status=status.HTTP_400_BAD_REQUEST
            )
        place_ids = day_data.get('place_ids', [])
        all_place_ids.extend(place_ids)

    places_dict = Place.objects.in_bulk(all_place_ids)
    missing_ids = set(all_place_ids) - set(places_dict.keys())
    if missing_ids:
        return Response(
            {
                'error': f'Places not found: {list(missing_ids)}'
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    hotel_cost = Decimal('0')
    activities_cost = Decimal('0')
    transport_cost = Decimal('0')
    total_cost = Decimal('0')

    itinerary = []

    for day_data in days_data:

        daily_places = []

        for place_id in day_data.get('place_ids', []):

            place = places_dict[place_id]

            hotel_cost += Decimal(str(place.hotel or 0))
            activities_cost += Decimal(str(place.activities or 0))
            transport_cost += Decimal(str(place.transport or 0))
            total_cost += Decimal(str(place.total_cost or 0))

            daily_places.append({
                'place_id': place.id,
                'name': place.name,
                'image_url': place.image_url,
                'address': place.address,
                'rating': place.rating,
            })

        itinerary.append({
            'day': day_data.get('day'),
            'places': daily_places
        })

    trip_cost = {
        'hotel': float(hotel_cost),
        'activities': float(activities_cost),
        'transport': float(transport_cost),
        'total': float(total_cost)
    }
    trip = Trip.objects.create(
        user=request.user,
        tour_guide_id=tour_guide_id,
        itinerary=itinerary,
        trip_cost=trip_cost
    )
    trip.places.set(places_dict.values())
    serializer = TripSerializer(trip)
    return Response(
        {
            'message': 'Trip saved successfully',
            'trip': serializer.data
        },
        status=status.HTTP_201_CREATED
    )



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_trips(request):
    trips = Trip.objects.filter(
        user=request.user
    ).order_by('-created_at')
    serializer = TripSerializer(trips, many=True)
    return Response(
        {
            'count': trips.count(),
            'trips': serializer.data
        },
        status=status.HTTP_200_OK
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_trip_details(request, trip_id):
    try:
        trip = Trip.objects.get(
            id=trip_id,
            user=request.user
        )
    except Trip.DoesNotExist:
        return Response(
            {'error': 'Trip not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    serializer = TripSerializer(trip)
    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
