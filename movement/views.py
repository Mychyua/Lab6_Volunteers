from drf_spectacular.utils import extend_schema
from rest_framework.viewsets import ModelViewSet

from .models import Volunteer, Event, Signup, Announcement
from .serializers import (
    VolunteerSerializer, EventSerializer, SignupSerializer, AnnouncementSerializer,
)


@extend_schema(tags=["Волонтёры"])
class VolunteerViewSet(ModelViewSet):
    """Регистрация и контакты волонтёров."""

    queryset = Volunteer.objects.order_by("id")
    serializer_class = VolunteerSerializer


@extend_schema(tags=["Мероприятия"])
class EventViewSet(ModelViewSet):
    """Планирование даты и места встречи."""

    queryset = Event.objects.order_by("id")
    serializer_class = EventSerializer


@extend_schema(tags=["Заявки"])
class SignupViewSet(ModelViewSet):
    """Запись волонтёра на мероприятие."""

    queryset = Signup.objects.order_by("id")
    serializer_class = SignupSerializer


@extend_schema(tags=["Объявления"])
class AnnouncementViewSet(ModelViewSet):
    """Сообщения для участников мероприятия."""

    queryset = Announcement.objects.order_by("id")
    serializer_class = AnnouncementSerializer
