from secrets import token_hex

from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Volunteer, Event, Signup, Announcement


class MovementTests(APITestCase):
    urls = ["/api/volunteers/", "/api/events/", "/api/signups/", "/api/announcements/"]

    def setUp(self):
        account = {"username": "student", "password": token_hex(12)}
        User.objects.create_user(**account)
        response = self.client.post("/api/token/", account, format="json")
        self.tokens = response.json()
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.tokens["access"])

    def test_jwt(self):
        self.client.credentials()
        for url in self.urls:
            self.assertEqual(self.client.get(url).status_code, 401)
            self.assertEqual(self.client.post(url, {}).status_code, 401)
            self.assertEqual(self.client.get(url + "1/").status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer invalid")
        self.assertEqual(self.client.get(self.urls[0]).status_code, 401)
        self.client.credentials()
        data = {"refresh": self.tokens["refresh"]}
        self.assertIn("access", self.client.post("/api/token/refresh/", data).json())

    def test_crud(self):
        records = [
            {"name": "Оля", "email": "olya@example.org"},
            {"title": "Уборка", "date": "2027-05-01", "place": "Парк"},
            {"volunteer": 1, "event": 1},
            {"event": 1, "text": "Сбор в 10 утра"},
        ]
        links = []
        for url, data in zip(self.urls, records):
            response = self.client.post(url, data, format="json")
            self.assertEqual(response.status_code, 201)
            link = url + str(response.json()["id"]) + "/"
            links.append(link)
            self.assertEqual(self.client.get(link).json(), response.json())
            self.assertEqual(self.client.put(link, data, format="json").status_code, 200)
            self.assertEqual(self.client.patch(link, data, format="json").status_code, 200)

        self.client.patch(links[0], {"name": "Ольга"}, format="json")
        self.assertEqual(self.client.get(links[0]).json()["name"], "Ольга")
        self.assertEqual(self.client.post(self.urls[2], records[2]).status_code, 400)
        for link in reversed(links):
            self.assertEqual(self.client.delete(link).status_code, 204)
            self.assertEqual(self.client.get(link).status_code, 404)

    def test_pages(self):
        for i in range(6):
            person = Volunteer.objects.create(name="Анна", email=f"a{i}@example.org")
            event = Event.objects.create(title="Сбор", date="2027-02-03", place="Парк")
            Signup.objects.create(volunteer=person, event=event)
            Announcement.objects.create(event=event, text="Встречаемся у входа")
        for url in self.urls:
            first = self.client.get(url).json()
            self.assertEqual(first["count"], 6)
            self.assertEqual(len(first["results"]), 5)
            self.assertIn("page=2", first["next"])
            second = self.client.get(url + "?page=2").json()
            self.assertEqual(len(second["results"]), 1)
            self.assertIsNone(second["next"])

    def test_swagger(self):
        self.client.credentials()
        self.assertContains(self.client.get("/swagger/"), "SwaggerUIBundle")
        schema = self.client.get("/api/schema/?format=json").json()
        jwt = schema["components"]["securitySchemes"]["jwtAuth"]
        self.assertEqual(jwt["scheme"], "bearer")
        for url in self.urls:
            self.assertIn({"jwtAuth": []}, schema["paths"][url]["get"]["security"])

    def test_frontend(self):
        response = self.client.options(self.urls[0], HTTP_ORIGIN="http://localhost:5173",
                                       HTTP_ACCESS_CONTROL_REQUEST_METHOD="GET")
        self.assertEqual(response["Access-Control-Allow-Origin"], "http://localhost:5173")
        self.assertIn("authorization", response["Access-Control-Allow-Headers"])
