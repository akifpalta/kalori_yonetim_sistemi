from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.meals.models import Meal
from apps.water.models import WaterIntake


class MobileApiTests(APITestCase):
    def register_payload(self, username="mobile_user", email="mobile@example.com"):
        return {
            "full_name": "Mobile User",
            "username": username,
            "email": email,
            "password": "StrongPass123!",
            "age": 28,
            "gender": "male",
            "height_cm": "180.00",
            "weight_kg": "82.00",
            "target_weight_kg": "78.00",
            "wake_time": "07:30",
            "sleep_time": "23:00",
            "activity_level": "moderate",
            "goal": "lose",
        }

    def auth_headers(self, user):
        token = RefreshToken.for_user(user).access_token
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

    def test_register_returns_jwt_tokens(self):
        response = self.client.post("/api/register", self.register_payload(), format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data["success"])
        self.assertIn("access", response.data["data"]["tokens"])
        self.assertIn("refresh", response.data["data"]["tokens"])
        self.assertEqual(response.data["data"]["user"]["username"], "mobile_user")

    def test_login_returns_jwt_tokens(self):
        self.client.post("/api/register", self.register_payload(), format="json")

        response = self.client.post(
            "/api/login",
            {"username": "mobile_user", "password": "StrongPass123!"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data["data"]["tokens"])

    def test_dashboard_requires_authentication(self):
        response = self.client.get("/api/dashboard")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_dashboard_returns_mobile_summary(self):
        user = User.objects.create_user(username="api_user", password="StrongPass123!")

        response = self.client.get("/api/dashboard", **self.auth_headers(user))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("calories", response.data["data"])
        self.assertIn("water", response.data["data"])
        self.assertIn("streak", response.data["data"])

    def test_food_add_creates_meal(self):
        user = User.objects.create_user(username="food_user", password="StrongPass123!")

        response = self.client.post(
            "/api/food/add",
            {"food_name": "Apple", "calories": "95.00", "protein": "0.50", "carbs": "25.00", "fat": "0.30"},
            format="json",
            **self.auth_headers(user),
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Meal.objects.filter(user=user, food_name="Apple").count(), 1)

    def test_water_add_creates_intake(self):
        user = User.objects.create_user(username="water_user", password="StrongPass123!")

        response = self.client.post(
            "/api/water/add",
            {"amount_ml": 250},
            format="json",
            **self.auth_headers(user),
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(WaterIntake.objects.filter(user=user, amount_ml=250).count(), 1)
