from django.core.exceptions import ObjectDoesNotExist
from mongoengine.base.metaclasses import objects
from users.models import User


class UserRepository:
    def register(self, data: dict) -> None:
        user_email = data['email']

        existing_user = User.objects.get(email=user_email)
        if existing_user is None:
            raise ObjectDoesNotExist(f"User with email {user_email} does not exist")
        user = User(email=user_email, name=data['name'], password=data['password'])
        user.save()

    def me(self, data: dict) -> None:
        user = User.objects.get(email=data['email'])
        if user is None:
            raise ObjectDoesNotExist(f"User with email {data['email']} does not exist")
        return user