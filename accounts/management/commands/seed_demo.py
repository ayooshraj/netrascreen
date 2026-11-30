from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from accounts.roles import DOCTOR, HEALTH_WORKER, ensure_roles
from patients.models import Patient, Village

DEMO_PASSWORD = "Demo@12345"  # demo data only


class Command(BaseCommand):
    help = "Create roles, demo villages, demo users and sample patients."

    def handle(self, *args, **options):
        ensure_roles()

        villages = {}
        for name, district, state in [
            ("Rampur", "Sitapur", "Uttar Pradesh"),
            ("Kheda", "Barmer", "Rajasthan"),
            ("Badlapur", "Nashik", "Maharashtra"),
            ("Sundarpur", "Purulia", "West Bengal"),
        ]:
            villages[name], _ = Village.objects.get_or_create(name=name, district=district, defaults={"state": state})

        users = {}
        for username, first, role in [
            ("asha_meena", "Meena", HEALTH_WORKER),
            ("dr_rao", "Dr. Rao", DOCTOR),
        ]:
            user, created = User.objects.get_or_create(username=username, defaults={"first_name": first})
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            user.groups.add(Group.objects.get(name=role))
            users[username] = user

        for name, age, sex, years, village in [
            ("Kamla Devi", 58, "F", 12, "Rampur"),
            ("Ramesh Yadav", 49, "M", 7, "Rampur"),
            ("Sita Bai", 63, "F", 15, "Kheda"),
            ("Mohan Patil", 55, "M", 9, "Badlapur"),
            ("Anita Mondal", 46, "F", 4, "Sundarpur"),
        ]:
            Patient.objects.get_or_create(
                name=name,
                village=villages[village],
                defaults={
                    "age": age, "sex": sex, "diabetes_years": years,
                    "consent_given": True, "created_by": users["asha_meena"],
                },
            )

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write(f"Health worker: asha_meena / {DEMO_PASSWORD}")
        self.stdout.write(f"Doctor:        dr_rao / {DEMO_PASSWORD}")
