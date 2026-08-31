from django.urls import path
from . import views

app_name = "samvaad"

urlpatterns = [
    path("", views.home, name="home"),
    path("provider/", views.provider, name="provider"),
    path("provider/speak/", views.provider_speak, name="provider_speak"),
    path("provider/text-to-isl/", views.text_to_isl, name="text_to_isl"),
    path("provider/api/text-to-isl/", views.text_to_isl_api, name="text_to_isl_api"),
    path("citizen/", views.citizen, name="citizen"),
    path("citizen/recognize/", views.recognize_gesture, name="recognize_gesture"),
    path("citizen/train/", views.train_gesture, name="train_gesture"),
    path("citizen/log/", views.log_citizen_conversion, name="log_citizen_conversion"),
    path("health/", views.health, name="health"),
]
