from django.db import transaction

from blood_requests.models import BloodRequest
from donors.models import Donor
from .models import BloodMatch


COMPATIBLE_DONOR_GROUPS = {
    'O-': ('O-',),
    'O+': ('O+', 'O-'),
    'A-': ('A-', 'O-'),
    'A+': ('A+', 'A-', 'O+', 'O-'),
    'B-': ('B-', 'O-'),
    'B+': ('B+', 'B-', 'O+', 'O-'),
    'AB-': ('AB-', 'A-', 'B-', 'O-'),
    'AB+': ('AB+', 'AB-', 'A+', 'A-', 'B+', 'B-', 'O+', 'O-'),
}

DISTRICT_ALIASES = {
    'kancheepuram': 'kanchipuram',
    'kanyakumari': 'kanniyakumari',
    'tiruchirappalli': 'trichy',
}


def _district_key(value):
    key = (value or '').strip().casefold()
    return DISTRICT_ALIASES.get(key, key)


def refresh_blood_matches():
    """Synchronize stored donor candidates for all open requests."""
    with transaction.atomic():
        requests = list(BloodRequest.objects.filter(status='open').order_by('pk'))
        request_ids = [request.pk for request in requests]
        BloodMatch.objects.exclude(blood_request_id__in=request_ids).delete()

        donors = list(
            Donor.objects.filter(available=True, age__gte=18, age__lte=65)
            .select_related('user')
            .order_by('district', 'donor_name', 'pk')
        )
        for blood_request in requests:
            compatible_groups = set(COMPATIBLE_DONOR_GROUPS.get(blood_request.blood_group, ()))
            desired = set()

            for donor in donors:
                if donor.blood_group not in compatible_groups:
                    continue
                desired.add(('donor', donor.pk))
                BloodMatch.objects.update_or_create(
                    blood_request=blood_request,
                    donor=donor,
                    defaults={
                        'is_local': _district_key(donor.district) == _district_key(blood_request.district),
                    },
                )

            existing = BloodMatch.objects.filter(blood_request=blood_request)
            stale_ids = [
                match.pk for match in existing
                if ('donor', match.donor_id) not in desired
            ]
            if stale_ids:
                BloodMatch.objects.filter(pk__in=stale_ids).delete()

    return BloodMatch.objects.filter(blood_request__status='open')
