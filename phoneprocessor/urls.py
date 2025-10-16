from django.urls import path
from .views import ProcessPhoneFileView
urlpatterns = [
    path('process-phonefile/', ProcessPhoneFileView.as_view(), name='process-phonefile'),
]
