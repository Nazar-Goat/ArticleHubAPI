from rest_framework import serializers


class BaseUserSerializer(serializers.Serializer):
    email = serializers.EmailField()


class UserRegisterSerializer(BaseUserSerializer):
    name = serializers.CharField(
        required=True,
        max_length=200
    )
    password = serializers.CharField(
        required=True,
        write_only=True,
        min_length=8
    )


class UserLoginSerializer(BaseUserSerializer):
    password = serializers.CharField(
        required=True,
        write_only=True,
        min_length=8
    )


class UserOutputSerializer(BaseUserSerializer):
    id = serializers.CharField()
    name = serializers.CharField()