from django.db import models


from Shopfloor.models.OperationModels import Parameters, ProcessFlow
from Shopfloor.models.ProjectModels import PartNo


from Shopfloor.models.WoModels import WorkOrderNumber


class MpiInspection(models.Model):
    part_number = models.ForeignKey(
        PartNo, on_delete=models.CASCADE, blank=True, null=True
    )
    processflow = models.ForeignKey(ProcessFlow,on_delete=models.CASCADE,blank=True,null=True)
    parameters = models.ForeignKey(Parameters,on_delete=models.CASCADE,blank=True,null=True)
    employee_code = models.CharField(max_length=20)
    charge_code = models.CharField(max_length=14, null=True)
    batch_code = models.CharField(max_length=4, null=True)
    vendor_code = models.CharField(max_length=8, null=True)
    part_code = models.CharField(max_length=3, null=True)
    time = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    image = models.BinaryField(blank=True, null=True)
    Mpi_Front = models.BinaryField(blank=True, null=True)
    Mpi_Back = models.BinaryField(blank=True, null=True)
    date_created = models.CharField(blank=True, null=True)
    status = models.CharField(max_length=10)

    def __str__(self):
        return f"Inspection {self.id} for part_no {self.part_number} , Part {self.part_code} , Batch {self.batch_code} , Charge {self.charge_code} , Status {self.status} , Date {self.date_created} , Time {self.time} ,Image {self.image}   ,Front {self.Mpi_Front} ,Back {self.Mpi_Back} "
