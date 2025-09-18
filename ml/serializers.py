# serializers.py
from rest_framework import serializers
from core.models import *

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]

class ClassRoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassRoom
        fields = ["id", "classname"]  # include other fields from your ClassRoom model if needed

class StudentSerializer(serializers.ModelSerializer):
    user = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Student
        fields = ["id", "user", "roll_number"]

    def get_user(self,obj):
        return obj.user.username