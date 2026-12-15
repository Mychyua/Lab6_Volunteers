from django.db import models


class Volunteer(models.Model):
    name = models.CharField(max_length=100, help_text="Имя волонтёра")
    email = models.EmailField(unique=True, help_text="Почта для связи")


class Event(models.Model):
    title = models.CharField(max_length=150, help_text="Название мероприятия")
    date = models.DateField(help_text="Дата в формате ГГГГ-ММ-ДД")
    place = models.CharField(max_length=150, help_text="Место встречи")


class Signup(models.Model):
    volunteer = models.ForeignKey(Volunteer, on_delete=models.CASCADE, help_text="ID волонтёра")
    event = models.ForeignKey(Event, on_delete=models.CASCADE, help_text="ID мероприятия")

    class Meta:
        unique_together = ("volunteer", "event")


class Announcement(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, help_text="ID мероприятия")
    text = models.TextField(help_text="Текст объявления")
