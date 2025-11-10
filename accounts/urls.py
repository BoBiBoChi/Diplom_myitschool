from django.urls import path
from .views import (
    auth_page, profile, profile_edit, create_collection,
    add_to_collection, remove_from_collection,
    delete_collection,
)
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', auth_page, name='auth_page'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('profile/', profile, name='profile'),
    path('profile/edit/', profile_edit, name='profile_edit'),
    path('profile/create_collection/', create_collection, name='create_collection'),
    path('add_to_collection/<str:item_type>/<int:pk>/', add_to_collection, name='add_to_collection'),
    path('collection/<int:collection_id>/remove_item/<int:item_id>/', remove_from_collection,
         name='remove_from_collection'),
    path('delete_collection/<int:collection_id>/', delete_collection, name='delete_collection'),
]

