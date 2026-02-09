from django.urls import path
from . import views

urlpatterns = [
    path('',views.main_views,name='main_page'),
    path('create/',views.create_user,name="create_user"),
    path('update/<int:pk>',views.update_user,name='update_user'),
    path('delete/<int:pk>',views.delete_user,name='delete_user'),
    path('setting/',views.setting,name='setting'),
    path('setting/edit',views.setting_edit,name='setting_edit'),


   ]