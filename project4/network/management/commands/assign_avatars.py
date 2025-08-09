import random
from django.core.management.base import BaseCommand
from network.models import User

class Command(BaseCommand):
    help = 'Assigns random avatars to users who do not have one.'

    def handle(self, *args, **options):
        users = User.objects.filter(profile_picture__exact='')
        for user in users:
            user.profile_picture = f'https://api.dicebear.com/8.x/avataaars/svg?seed={user.username}'
            user.save()
        self.stdout.write(self.style.SUCCESS(f'Successfully assigned avatars to {users.count()} users.'))