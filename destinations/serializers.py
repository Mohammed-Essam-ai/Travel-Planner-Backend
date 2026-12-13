from rest_framework import serializers
from .models import *


class PlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model=Place
        fields='__all__'


class FavouritePlaceSerializer(serializers.ModelSerializer):
    place = PlaceSerializer(read_only=True)

    class Meta:
        model = FavouritePlace
        fields = ("id", "place", "created_at")


class FeedbackSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Feedback
        fields = ["id", "user", "username", "place", "rating", "comment", "created_at"]
        read_only_fields = ["id", "user", "username", "place", "created_at"]


class TripTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model=TripType
        fields='__all__'


class TransportationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Transportation
        fields='__all__'


class InterestSerializer(serializers.ModelSerializer):
    class Meta:
        model=Interest
        fields='__all__'        


class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model=Budget
        fields='__all__'


class TripSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trip
        fields = [
            'id',
            'user',
            'tour_guide_id',
            'itinerary',
            'trip_cost',
            'places',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'user',
            'created_at',
            'updated_at'
        ]
