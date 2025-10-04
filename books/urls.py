from django.urls import path
from . import views

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('book/<int:pk>/', views.book_detail, name='book_detail'),
    path('book/edit/<int:pk>/', views.edit_book, name='edit_book'),
    path('book/delete/<int:pk>/', views.delete_book, name='delete_book'),
    path('add/', views.add_book, name='add_book'),
    path('review/<int:book_id>/', views.add_review, name='add_review'),
    path('review/edit/<int:pk>/', views.edit_review, name='edit_review'),
    path('review/delete/<int:pk>/', views.delete_review, name='delete_review'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
