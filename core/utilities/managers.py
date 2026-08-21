from django.db import models


class TahunAjaranManager(models.Manager):
    def get_active(self):
        return self.filter(is_active=True).first()
