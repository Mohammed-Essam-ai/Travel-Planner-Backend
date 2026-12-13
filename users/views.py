from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .models import *
from .serializers import *
from rest_framework.decorators import api_view


# Register
class RegisterView(APIView):

    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'message': 'Account created successfully',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'role': user.profile.role
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token)
                }
            }, status=status.HTTP_201_CREATED)
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Update User Email / Password
class UpdateUserView(APIView):
    permission_classes = [IsAuthenticated]
    def patch(self, request):
        serializer = UpdateUserSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'User information updated successfully',
                'email': request.user.email
            }, status=status.HTTP_200_OK)
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Get My Profile
class MyProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = request.user
        user_profile = user.profile
        if user_profile.role == 'traveler':
            profile = user_profile.traveler_profile
            serializer = TravelerProfileSerializer(profile)
        else:
            profile = user_profile.tourguide_profile
            serializer = TourGuideProfileSerializer(profile)
        return Response({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user_profile.role,
            'profile': serializer.data
        }, status=status.HTTP_200_OK)


# Update Traveler Profile
class UpdateTravelerProfileView(APIView):
    
    permission_classes = [IsAuthenticated]
    
    def patch(self, request):
        user_profile = request.user.profile
        if user_profile.role != 'traveler':
            return Response({
                'error': 'This endpoint is only for travelers'
            }, status=status.HTTP_403_FORBIDDEN)
        profile = user_profile.traveler_profile
        serializer = TravelerProfileSerializer(
            profile,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Traveler profile updated successfully',
                'profile': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


# Update Tour Guide Profile
class UpdateTourGuideProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def patch(self, request):
        user_profile = request.user.profile
        if user_profile.role != 'tour_guide':
            return Response({
                'error': 'This endpoint is only for tour guides'
            }, status=status.HTTP_403_FORBIDDEN)
        profile = user_profile.tourguide_profile
        serializer = TourGuideProfileSerializer(
            profile,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Tour guide profile updated successfully',
                'profile': serializer.data
            }, status=status.HTTP_200_OK)
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

@api_view(['GET'])
def get_tour_guides(request):
    tour_guides=TourGuideProfile.objects.all()
    serializer=TourGuideProfileSerializer(tour_guides,many=True)
    return Response(serializer.data)

