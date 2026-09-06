import jwt
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from mongoengine.errors import DoesNotExist, ValidationError as MongoValidationError

from .models import User
from .jwt_utils import JWTUtils



class JWTService(BaseAuthentication):

    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')

        if auth_header is None or not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(" ", 1)[1]

        try:
            payload = JWTUtils.decode_token(token)
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Signature expired. Please log in again.')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token. Please log in again.')

        if payload.get('type') != 'access':
            raise AuthenticationFailed('Invalid token. Please log in again.')

        try:
            user = User.objects.get(id=payload['user_id'])
        except (DoesNotExist, MongoValidationError):
            raise AuthenticationFailed('User not found.')

        return (user, token)