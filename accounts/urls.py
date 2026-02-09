from django.urls import path
from . import views
urlpatterns = [
    path('signin/',views.sign_in.as_view(),name='singin'),
    path('username_change/',views.user_name_change,name='username_change'),
]
