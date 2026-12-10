from rest_framework import serializers
from django.contrib.auth.models import User
from .models import *


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES,default='traveler')
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role']

    def create(self, validated_data):
        role = validated_data.pop('role')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        user_profile = UserProfile.objects.create(user=user,role=role)
        if role == 'traveler':
            TravelerProfile.objects.create(user_profile=user_profile)
        elif role == 'tour_guide':
            TourGuideProfile.objects.create(user_profile=user_profile)
        return user


class UpdateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'password']

    def update(self, instance, validated_data):
        instance.email = validated_data.get('email', instance.email)
        if 'password' in validated_data:
            instance.set_password(validated_data['password'])
        instance.save()
        return instance
    

class TravelerProfileSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = TravelerProfile
        fields = [
            'profile_image',
            'country',
            'bio',
        ]


class TourGuideProfileSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = TourGuideProfile
        fields = [
            'bio',
            'languages',
            'interests',
            'preferred_budget',
            'phone',
        ]

    def validate_languages(self, value):
        
        allowed_languages = [choice[0]for choice in TourGuideProfile.LANGUAGE_CHOICES]
        
        for language in value:
            if language not in allowed_languages:
                raise serializers.ValidationError(
                    f"Invalid language: {language}"
                )
        return value

    def validate_interests(self, value):
        
        allowed_interests = [choice[0]for choice in TourGuideProfile.INTEREST_CHOICES]
        
        for interest in value:
            if interest not in allowed_interests:
                raise serializers.ValidationError(
                    f"Invalid interest: {interest}"
                )
        return value        