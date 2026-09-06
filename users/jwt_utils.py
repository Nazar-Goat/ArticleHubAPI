import jwt
from datetime import datetime, timedelta
from articleHub import settings

ACCESS_TOKEN_LIFETIME = timedelta(minutes=30)
REFRESH_TOKEN_LIFETIME = timedelta(days=7)


class JWTUtils:

    @staticmethod
    def generate_token( user):
        now = datetime.utcnow()

        access_payload = {
            'user_id': str(user.id),
            'type': 'access',
            'exp': now + ACCESS_TOKEN_LIFETIME,
            'iat': now,
        }

        refresh_payload = {
            'user_id': str(user.id),
            'type': 'refresh',
            'exp': now + REFRESH_TOKEN_LIFETIME,
            'iat': now,
        }

        access_token = jwt.encode(access_payload, settings.SECRET_KEY, algorithm='HS256')
        refresh_token = jwt.encode(refresh_payload, settings.SECRET_KEY, algorithm='HS256')
        return {'access': access_token, 'refresh': refresh_token}

    @staticmethod
    def decode_token(token):
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=['HS256']
        )