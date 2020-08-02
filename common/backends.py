from django.db.models.functions import Lower
from rest_framework_datatables.filters import DatatablesFilterBackend


class DatatablesBackend(DatatablesFilterBackend):
    def get_ordering(self, getter, fields):
        ordering = super(DatatablesBackend, self).get_ordering(getter, fields)
        ordering = [Lower(order) for order in ordering]
        return ordering
