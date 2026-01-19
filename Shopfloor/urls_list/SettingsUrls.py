"""
This module defines URL patterns for settings-related views, including QR code generation
and file transfer functionalities.
"""

from django.urls import path

from Accounts import views

from ..views.settings import (
    CreateUser,
    ExtraViews,
    FolderViews,
    QrViews,
    rs232folderMaker,
    upload,
)

ExtraUrls = [
    path("runserver_log/", ExtraViews.show_runserver_log, name="runserver_log"),
    path("test_bapi/", ExtraViews.TestBapi, name="test_bapi"),
    path("exportlogs/", ExtraViews.export_qmslogs_excel, name="export_qmslogs_excel"),
    path("generate_qr", ExtraViews.regenerate_qr_code, name="generate"),
    path("pcd/upload/", upload.upload_pcd_excel, name="pcd_upload"),
    path("pcd/template/", upload.download_pcd_template, name="pcd_template"),
]

QrUrls = [
    path("QrcodePage", QrViews.QrcodePage, name="QrcodePage"),
    path("MakeQrCode/", QrViews.MakeQrCode, name="MakeQrCode"),
    path("test", ExtraViews.Testing, name="test"),
]

fileTransferurls = [
    path("transfer_folder/", rs232folderMaker.transfer_folder, name="transfer-folder"),
    path("fileConfig/", rs232folderMaker.fileMover, name="fileConfig"),
    path(
        "view_remote_files/",
        rs232folderMaker.view_remote_files,
        name="view_remote_files",
    ),
]


loginUrls = [
    path("", views.AuthSignIn, name="signin"),
]

FolderUrls = [
    path("cfolder", FolderViews.CommonFolder, name="cfolder"),
    path("devicelist", rs232folderMaker.DeviceList, name="devicelist"),
    path("add-device/", rs232folderMaker.add_device, name="add_device"),
]

UserUrls = [
    path("getEmployeeList/", CreateUser.getEmployeeListData, name="getEmployeeList"),
    path("createUserApi/", CreateUser.UserCreation, name="createUserApi"),
    path("create_user", CreateUser.createUser, name="create_user"),
    path(
        "change_employee_role/",
        CreateUser.change_employee_role,
        name="change_employee_role",
    ),
]

urlpatterns = [
    *QrUrls,
    *FolderUrls,
    *UserUrls,
    *loginUrls,
    *fileTransferurls,
    *ExtraUrls,
]
