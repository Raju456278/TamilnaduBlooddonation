from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from blood_requests.models import BloodRequest, TAMIL_NADU_DISTRICTS as REQUEST_DISTRICTS
from dashboard.views import get_dashboard_stats
from donors.models import Donor
from hospitals.models import Hospital, TAMIL_NADU_DISTRICTS as HOSPITAL_DISTRICTS

from .serializers import (
    PublicBloodRequestSerializer,
    PublicDonorSerializer,
    PublicHospitalSerializer,
)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def public_stats(request):
    stats = get_dashboard_stats()
    keys = (
        'total_donors',
        'pending_requests',
        'registered_hospitals',
        'registered_blood_banks',
        'successful_donations',
    )
    return Response({key: stats[key] for key in keys})


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def public_districts(request):
    return Response({
        'donors': [
            {'value': value, 'label': label}
            for value, label in Donor.DISTRICTS
        ],
        'requests': [
            {'value': value, 'label': label}
            for value, label in REQUEST_DISTRICTS
        ],
        'blood_banks': [
            {'value': value, 'label': label}
            for value, label in HOSPITAL_DISTRICTS
        ],
    })


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def public_donors(request):
    donors = Donor.objects.filter(available=True).select_related('user')
    blood_group = request.query_params.get('blood_group', '').strip()
    district = request.query_params.get('district', '').strip()
    if blood_group:
        donors = donors.filter(blood_group=blood_group)
    if district:
        donors = donors.filter(district__iexact=district)
    serializer = PublicDonorSerializer(donors, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def public_requests(request):
    requests = BloodRequest.objects.filter(status='open')
    blood_group = request.query_params.get('blood_group', '').strip()
    district = request.query_params.get('district', '').strip()
    if blood_group:
        requests = requests.filter(blood_group=blood_group)
    if district:
        requests = requests.filter(district__iexact=district)
    serializer = PublicBloodRequestSerializer(requests, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def public_blood_banks(request):
    hospitals = Hospital.objects.filter(verification_status='approved').order_by('name')
    district = request.query_params.get('district', '').strip()
    if district:
        hospitals = hospitals.filter(district__iexact=district)
    serializer = PublicHospitalSerializer(hospitals, many=True)
    return Response(serializer.data)
