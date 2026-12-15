from pathlib import Path
from secrets import token_urlsafe

from django.contrib.auth.models import User

if not User.objects.filter(username="student").exists():
    password = token_urlsafe(12)
    User.objects.create_user(username="student", password=password)
    Path("login.txt").write_text(
        '{"username": "student", "password": "' + password + '"}',
        encoding="utf-8",
    )

print("Swagger login: login.txt")
