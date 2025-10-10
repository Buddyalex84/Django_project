from .import views
from django.urls import path
from .views import input_name,add_task,update_task,delete_task


urlpatterns = [
    path('user_creation/',input_name,name='name'),
    path('add_task/',add_task,name='add_task'),
    path("update_task/",update_task,name="update_task"),
    path("delete_task",delete_task,name="delete_task"),
]