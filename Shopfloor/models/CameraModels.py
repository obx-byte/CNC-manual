from django.db import models

from Shopfloor.models.WoModels import WorkOrderNumber


class MpiInspection(models.Model):
    work_order_number = models.ForeignKey(
        WorkOrderNumber, on_delete=models.CASCADE, blank=True, null=True
    )
    employee_code = models.CharField(max_length=20)
    charge_code = models.CharField(max_length=14, null=True)
    batch_code = models.CharField(max_length=4, null=True)
    vendor_code = models.CharField(max_length=8, null=True)
    part_code = models.CharField(max_length=3, null=True)
    time = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    image = models.BinaryField(blank=True, null=True)
    date_created = models.CharField(blank=True, null=True)
    status = models.CharField(max_length=10)

    def __str__(self):
        return f"Inspection {self.id} for WO {self.work_order_number}"
