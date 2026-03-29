from django.core.management.base import BaseCommand
from grievances.models import Department


class Command(BaseCommand):
    help = 'Seed initial departments'

    def handle(self, *args, **options):
        departments = [
            ('Computer Science & Engineering', 'CSE'),
            ('Electronics & Communication', 'ECE'),
            ('Mechanical Engineering', 'ME'),
            ('Civil Engineering', 'CE'),
            ('Information Technology', 'IT'),
            ('Electrical Engineering', 'EE'),
            ('Business Administration', 'MBA'),
            ('Physics', 'PHY'),
            ('Mathematics', 'MATH'),
            ('Student Affairs', 'SA'),
            ('Hostel Administration', 'HA'),
            ('Finance & Accounts', 'FIN'),
            ('Library', 'LIB'),
            ('Sports', 'SPORT'),
            ('Examination Cell', 'EXAM'),
        ]
        for name, code in departments:
            dept, created = Department.objects.get_or_create(code=code, defaults={'name': name})
            if created:
                self.stdout.write(f'  Created: {name}')
        self.stdout.write(self.style.SUCCESS('✓ Departments seeded successfully!'))
