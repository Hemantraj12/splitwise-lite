from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from expenses.models import Expense, Group

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "username", "password"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username"]


class GroupSerializer(serializers.ModelSerializer):
    members = UserSerializer(many=True, read_only=True)

    class Meta:
        model = Group
        fields = ["id", "name", "members", "created_at"]


class AddMemberSerializer(serializers.Serializer):
    username = serializers.CharField()

    def validate_username(self, value):
        try:
            return User.objects.get(username=value)
        except User.DoesNotExist as error:
            raise serializers.ValidationError("No user with this username") from error


class ExpenseSerializer(serializers.ModelSerializer):
    paid_by = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    participants = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), many=True)

    class Meta:
        model = Expense
        fields = ["id", "description", "amount", "paid_by", "participants", "created_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be positive")
        return value

    def validate(self, attrs):
        group = self.context["group"]
        member_ids = set(group.members.values_list("id", flat=True))
        if attrs["paid_by"].id not in member_ids:
            raise serializers.ValidationError({"paid_by": "Payer must be a member of the group"})
        if not attrs["participants"]:
            raise serializers.ValidationError({"participants": "Choose at least one person"})
        if any(user.id not in member_ids for user in attrs["participants"]):
            raise serializers.ValidationError({"participants": "Everyone must be in the group"})
        return attrs
