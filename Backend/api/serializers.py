from rest_framework import serializers

from blood_requests.models import BloodRequest
from donors.models import Donor
from hospitals.models import Hospital


class PublicDonorSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    district_name = serializers.CharField(source='get_district_display', read_only=True)

    class Meta:
        model = Donor
        fields = ('id', 'name', 'blood_group', 'age', 'district', 'district_name')

    def get_name(self, donor):
        return donor.display_name()


class PublicBloodRequestSerializer(serializers.ModelSerializer):
    district_name = serializers.CharField(source='get_district_display', read_only=True)

    class Meta:
        model = BloodRequest
        fields = (
            'id',
            'patient_name',
            'blood_group',
            'units',
            'hospital',
            'district',
            'district_name',
            'taluka',
            'contact_phone',
            'needed_by',
            'priority',
            'notes',
        )


class PublicHospitalSerializer(serializers.ModelSerializer):
    district_name = serializers.CharField(source='get_district_display', read_only=True)
    centre_type_name = serializers.CharField(source='get_centre_type_display', read_only=True)

    class Meta:
        model = Hospital
        fields = (
            'id',
            'name',
            'address',
            'phone',
            'district',
            'district_name',
            'centre_type',
            'centre_type_name',
        )
