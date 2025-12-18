from django.urls import path
from . import views

app_name = "tickets"

urlpatterns = [
    # Public
    path("", views.home, name="home"),
    path("raise/", views.raise_ticket, name="raise_ticket"),
    path("track/", views.track_ticket, name="track_ticket"),

    # Admin-only
    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin-logout/", views.admin_logout, name="admin_logout"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("update/<int:pk>/", views.update_ticket, name="update_ticket"),

    path('export/excel/', views.export_excel, name='export_excel'),
    path('export/pdf/', views.export_pdf, name='export_pdf'),

]
