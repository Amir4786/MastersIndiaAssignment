from django.urls import path
from . import views

urlpatterns = [
    path("", views.list_campaigns, name="list_campaigns"),
    path("create/", views.create_campaign, name="create_campaign"),
    path("<int:pk>/", views.get_campaign, name="get_campaign"),
    path("<int:pk>/update/", views.update_campaign, name="update_campaign"),
    path("<int:pk>/delete/", views.delete_campaign, name="delete_campaign"),
    path("available/", views.available_campaigns, name="available_campaigns"),
]
