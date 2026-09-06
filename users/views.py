from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from mongoengine.errors import NotUniqueError

from .models import User
from .serializers import UserRegisterSerializer, UserLoginSerializer, UserOutputSerializer
from .jwt_utils import JWTUtils
from .tasks import send_welcome_email


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = User(email=data["email"], name=data["name"])
        user.set_password(data["password"])
        try:
            user.save()
        except NotUniqueError:
            return Response(
                {"email": "User with this email already exists"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        send_welcome_email.delay(user.email)

        output = UserOutputSerializer({"id": str(user.id), "email": user.email, "name": user.name})
        return Response(output.data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            user = User.objects.get(email=data["email"])
        except User.DoesNotExist:
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.check_password(data["password"]):
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        tokens = JWTUtils.generate_token(user)
        return Response(tokens, status=status.HTTP_200_OK)


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        output = UserOutputSerializer({"id": str(user.id), "email": user.email, "name": user.name})
        return Response(output.data)