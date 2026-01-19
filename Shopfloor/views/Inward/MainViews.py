# pylint: disable=R0801
"""MainViews for Inward app."""

import traceback
from datetime import datetime

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from Accounts.models import Employee
from Shopfloor.utils.createLog import CreateLog

from ...models.InvoiceModels import (
    BatchNo,
    Forging,
    HeatTreatment,
    Invoice,
    RawMaterial,
)
from ...models.ProjectModels import QmsProject
from ...services import callBapi


@login_required(login_url="signin")
def InvoiceList(request):
    """Render invoice list page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        slug = request.session.get("selected_project_id")
        if not slug:
            return redirect("ProjectList")
        project = get_object_or_404(QmsProject, slug=slug)
        invoices = Invoice.objects.filter(qmsproject=project)
        return render(
            request,
            "Inward/InvoiceList.html",
            {"invoices": invoices, "name": "invoiceList"},
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@login_required(login_url="signin")
def RmList(request):
    """Render raw material list page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        slug = request.session.get("selected_project_id")
        if not slug:
            return redirect("ProjectList")

        slug = request.session.get("selected_project_id")
        if not slug:
            return redirect("ProjectList")
        raw_material = RawMaterial.objects.filter(invoice__qmsproject__slug=slug)
        return render(
            request,
            "Inward/rm/RmList.html",
            {
                "raw_material": raw_material,
                "name": "RmList",
            },
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@login_required(login_url="signin")
def BatchList(request):
    """Render batch list page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        slug = request.session.get("selected_project_id")
        if not slug:
            return redirect("ProjectList")
        invoices = Invoice.objects.filter(qmsproject__slug=slug)
        return render(
            request,
            "Inward/forge/batchList.html",
            {"invoices": invoices, "name": "batchList"},
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@login_required(login_url="signin")
def HeatTreatmentList(request):
    """Render heat treatment list page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        slug = request.session.get("selected_project_id")
        if not slug:
            return redirect("ProjectList")
        heats = HeatTreatment.objects.filter(invoice__qmsproject__slug=slug)
        return render(request, "Inward/heat_treatment/HeatList.html", {"heats": heats})
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@login_required(login_url="signin")
def HeatSet(request, heat_id):
    """Render heat set page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        heatTreatment = get_object_or_404(HeatTreatment, id=heat_id)

        return render(
            request,
            "Inward/heat_treatment/heatSet.html",
            {
                "heatTreatment": heatTreatment,
                "name": "HeatSet",
            },
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@login_required(login_url="signin")
def forgeList(request, invoice_id):
    """Render forge set page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        invoice = get_object_or_404(Invoice, id=invoice_id)
        forging = getattr(invoice, "ForgeBatches", None)
        return render(
            request,
            "Inward/forge/forgeSet.html",
            {
                "invoice": invoice,
                "forging": forging,
                "name": "forgeSet",
            },
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@login_required(login_url="signin")
def RmSet(request, heat_id):
    """Render raw material set page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        rawMaterial = get_object_or_404(RawMaterial, id=heat_id)
        return render(
            request,
            "Inward/rm/RmSet.html",
            {
                "rawMaterial": rawMaterial,
                "name": "RmSet",
            },
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def GetInvoiceDetails(request):
    """Render get invoice details page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        return render(request, "Inward/getInvoice.html", {"name": "getInvoice"})
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def GetInvoiceDetailsForRm(request):
    """Render get invoice details page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        return render(request, "Inward/rm/getRm.html", {"name": "getInvoice"})
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def GetInvoiceDetailsForForge(request):
    """Render get invoice details page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        return render(request, "Inward/forge/getForge.html", {"name": "getInvoice"})
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


def GetInvoiceDetailsForHM(request):
    """Render get invoice details page."""
    employee = Employee.objects.get(employee_code=request.user)
    if employee.role.role_id in ["3", "4", "5", "6"]:
        return render(
            request,
            "Inward/heat_treatment/getHeatTreatment.html",
            {"name": "getInvoice"},
        )
    CreateLog(request, 1, "Unauthorized Role")
    logout(request)
    return redirect("signin")


@require_POST
def get_invoice_sample(request):
    """Fetch invoice sample data from BAPI."""
    try:

        slug = request.session.get("selected_project_id")

        plant = QmsProject.objects.get(slug=slug)
        plant = plant.plant.code
        if not slug:
            return redirect("ProjectList")
        GrnNumber = request.POST.get("invoice_number")
        if not GrnNumber:
            return JsonResponse({"error": "Invoice number is required."}, status=400)
        grndata = callBapi.call_bapi(
            "ZPP_FM_MATWORKCENTER_DET",
            {"PLANT": plant, "LV_INVNO": GrnNumber, "LV_FLAG": "H"},
        )
        grn_det = grndata["data"].get("IT_GRN_HEAT_DET", [])
        if not grn_det:
            return JsonResponse(
                {"error": "No data found for the provided invoice number."}, status=404
            )
        sample_batches = [
            {"batch_no": item["CHARG"], "batch_qty": int(float(item["MENGE"]))}
            for item in grn_det
            if item.get("CHARG")
            and item.get("MENGE")
            and str(item["MENGE"]).replace(".", "", 1).isdigit()
        ]

        latest_invoiceSet = None

        for sets in grn_det:
            if sets.get("V_NAME") and sets.get("BUDAT_MKPF") and sets.get("MAKTX"):
                try:
                    invoice_date = datetime.strptime(
                        sets["BUDAT_MKPF"], "%Y%m%d"
                    ).date()
                except ValueError:
                    continue  # skip invalid dates

                if (
                    not latest_invoiceSet
                    or invoice_date > latest_invoiceSet["invoice_date"]
                ):
                    latest_invoiceSet = {
                        "vendor_name": sets["V_NAME"],
                        "invoice_date": invoice_date,
                        "materialDescription": sets["MAKTX"],
                    }
        subcontractHT = list({item["ABLAD"] for item in grn_det if item.get("ABLAD")})
        purchaseRm = list({item["SGTXT"] for item in grn_det if item.get("SGTXT")})
        return JsonResponse(
            {
                "batches": sample_batches,
                "subcontractHT": subcontractHT,
                "purchaseRm": purchaseRm,
                "invoice_qty": len(sample_batches),
                "invoiceSet": latest_invoiceSet,
            }
        )

    except:
        CreateLog(request, 1, traceback.format_exc())
        return JsonResponse({"error": "Something Went Wrong"}, status=500)


@require_POST
def save_invoice_data(request):
    slug = request.session.get("selected_project_id")
    if not slug:
        return JsonResponse({"error": "Project not found"}, status=400)

    project = get_object_or_404(QmsProject, slug=slug)

    invoice_number = request.POST.get("invoice_number")
    invoiceDate = request.POST.get("invoiceDate")
    materialDescription = request.POST.get("materialDescription")
    vendorName = request.POST.get("vendorName")

    batch_nos = request.POST.getlist("batch_no[]")
    batch_qtys = request.POST.getlist("batch_qty[]")
    purchaseRm = request.POST.getlist("purchaseRm[]")
    subcontractHT = request.POST.getlist("subcontractHT[]")

    redirect_to = request.POST.get("redirect_to")  # ✅ FROM FRONTEND

    if not all([invoice_number, invoiceDate, materialDescription, vendorName]):
        return JsonResponse({"message": "Missing required fields"}, status=400)

    invoice = Invoice.objects.create(
        invoice_number=invoice_number,
        invoice_date=invoiceDate,
        qmsproject=project,
        vendor_name=vendorName,
        material_description=materialDescription,
    )

    # ✅ Batch Page
    if batch_nos:

        Forging.objects.create(invoice=invoice)
        for b_no, b_qty in zip(batch_nos, batch_qtys):
            BatchNo.objects.create(invoice=invoice, batch_no=b_no, batch_qty=b_qty)
        CreateLog(
            request, 0, f"Saved Batch Details for Invoice {invoice.invoice_number}"
        )

    # ✅ RM Page
    if purchaseRm:
        for heat in purchaseRm:
            RawMaterial.objects.create(invoice=invoice, heat_number=heat)
        CreateLog(
            request,
            0,
            f"Saved Raw Material Details for Invoice {invoice.invoice_number}",
        )

    # ✅ Heat Treatment Page
    if subcontractHT:
        for ht in subcontractHT:
            HeatTreatment.objects.create(invoice=invoice, charge_number=ht)
        CreateLog(
            request,
            0,
            f"Saved Heat Treatment Details for Invoice {invoice.invoice_number}",
        )

    # ✅ RETURN REDIRECT URL
    return JsonResponse(
        {
            "message": f"Invoice {invoice.invoice_number} saved successfully",
            "redirect_url": redirect_to,
        }
    )
