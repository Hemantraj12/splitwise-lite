from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from expenses.balances import split_amount, suggest_settlements

User = get_user_model()


class SplitTests(SimpleTestCase):
    def test_split_gives_leftover_cents_to_first_people(self):
        self.assertEqual(
            split_amount(Decimal("10.00"), 3), [Decimal("3.34"), Decimal("3.33"), Decimal("3.33")]
        )

    def test_split_always_adds_up(self):
        for amount in ["0.01", "7.77", "100.00", "33.33"]:
            self.assertEqual(sum(split_amount(Decimal(amount), 7)), Decimal(amount))

    def test_settlements_clear_all_debts(self):
        balances = {1: Decimal("30.00"), 2: Decimal("-10.00"), 3: Decimal("-20.00")}
        settlements = suggest_settlements(balances)
        self.assertEqual(settlements, [(3, 1, Decimal("20.00")), (2, 1, Decimal("10.00"))])


class ApiTests(APITestCase):
    def setUp(self):
        self.anna = User.objects.create_user("anna", password="pass-12345")
        self.bob = User.objects.create_user("bob", password="pass-12345")
        self.chris = User.objects.create_user("chris", password="pass-12345")
        self.login(self.anna)
        response = self.client.post("/api/groups/", {"name": "Flat 4B"})
        self.group_id = response.data["id"]
        for name in ["bob", "chris"]:
            self.client.post(f"/api/groups/{self.group_id}/members/", {"username": name})

    def login(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def add_expense(self, amount, paid_by, participants):
        return self.client.post(
            f"/api/groups/{self.group_id}/expenses/",
            {
                "description": "Groceries",
                "amount": amount,
                "paid_by": paid_by.id,
                "participants": [p.id for p in participants],
            },
            format="json",
        )

    def test_register_and_login(self):
        self.client.credentials()
        response = self.client.post(
            "/api/auth/register/", {"username": "dana", "password": "a-long-password-1"}
        )
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        response = self.client.post(
            "/api/auth/login/", {"username": "dana", "password": "a-long-password-1"}
        )
        self.assertIn("token", response.data)

    def test_requires_login(self):
        self.client.credentials()
        self.assertEqual(self.client.get("/api/groups/").status_code, 401)

    def test_creator_and_added_members_are_in_group(self):
        response = self.client.get(f"/api/groups/{self.group_id}/")
        names = sorted(member["username"] for member in response.data["members"])
        self.assertEqual(names, ["anna", "bob", "chris"])

    def test_outsider_cannot_see_group(self):
        outsider = User.objects.create_user("eve", password="pass-12345")
        self.login(outsider)
        self.assertEqual(self.client.get(f"/api/groups/{self.group_id}/").status_code, 404)
        self.assertEqual(self.client.get("/api/groups/").data, [])

    def test_add_unknown_member(self):
        response = self.client.post(f"/api/groups/{self.group_id}/members/", {"username": "nobody"})
        self.assertEqual(response.status_code, 400)

    def test_expense_validation(self):
        outsider = User.objects.create_user("eve", password="pass-12345")
        self.assertEqual(self.add_expense("-5", self.anna, [self.bob]).status_code, 400)
        self.assertEqual(self.add_expense("5", outsider, [self.bob]).status_code, 400)
        self.assertEqual(self.add_expense("5", self.anna, [outsider]).status_code, 400)
        self.assertEqual(self.add_expense("5", self.anna, []).status_code, 400)

    def test_balances_and_settlements(self):
        self.assertEqual(
            self.add_expense("90.00", self.anna, [self.anna, self.bob, self.chris]).status_code, 201
        )
        self.add_expense("30.00", self.bob, [self.bob, self.chris])

        response = self.client.get(f"/api/groups/{self.group_id}/balances/")

        balances = {row["user"]: row["amount"] for row in response.data["balances"]}
        self.assertEqual(
            balances,
            {"anna": Decimal("60.00"), "bob": Decimal("-15.00"), "chris": Decimal("-45.00")},
        )
        settlements = [(s["from"], s["to"], s["amount"]) for s in response.data["settlements"]]
        self.assertEqual(
            settlements, [("chris", "anna", Decimal("45.00")), ("bob", "anna", Decimal("15.00"))]
        )

    def test_expenses_list(self):
        self.add_expense("12.50", self.bob, [self.anna, self.bob])
        response = self.client.get(f"/api/groups/{self.group_id}/expenses/")
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["amount"], "12.50")
