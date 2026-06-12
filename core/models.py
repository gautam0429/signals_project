from django.db import models

class MainModel(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class LogModel(models.Model):
    message = models.CharField(max_length=255)

    def __str__(self):
        return self.message