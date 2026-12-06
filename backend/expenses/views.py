from rest_framework import generics, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from expenses.balances import calculate_balances, suggest_settlements
from expenses.serializers import (
    AddMemberSerializer,
    ExpenseSerializer,
    GroupSerializer,
    RegisterSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class GroupViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = GroupSerializer

    def get_queryset(self):
        return self.request.user.expense_groups.prefetch_related("members").order_by("name")

    def perform_create(self, serializer):
        group = serializer.save(created_by=self.request.user)
        group.members.add(self.request.user)

    @action(detail=True, methods=["post"])
    def members(self, request, pk=None):
        group = self.get_object()
        serializer = AddMemberSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        group.members.add(serializer.validated_data["username"])
        return Response(GroupSerializer(group).data)

    @action(detail=True, methods=["get", "post"])
    def expenses(self, request, pk=None):
        group = self.get_object()
        if request.method == "GET":
            expenses = group.expenses.prefetch_related("participants")
            return Response(ExpenseSerializer(expenses, many=True).data)
        serializer = ExpenseSerializer(data=request.data, context={"group": group})
        serializer.is_valid(raise_exception=True)
        serializer.save(group=group)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def balances(self, request, pk=None):
        group = self.get_object()
        balances = calculate_balances(group.expenses.prefetch_related("participants"))
        names = dict(group.members.values_list("id", "username"))
        return Response(
            {
                "balances": [
                    {"user": names.get(uid, uid), "amount": amount}
                    for uid, amount in sorted(balances.items(), key=lambda item: item[1])
                ],
                "settlements": [
                    {"from": names.get(a, a), "to": names.get(b, b), "amount": amount}
                    for a, b, amount in suggest_settlements(balances)
                ],
            }
        )
