from django.db import models
from django.forms import model_to_dict


class SerializableModel:

    def _to_json(self):
        return model_to_dict(self)


class Rule(models.Model, SerializableModel):
    name = models.CharField(max_length=128)
    transformer_payload = models.TextField()

    def __str__(self):
        return self.name
