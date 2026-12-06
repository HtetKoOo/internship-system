from django.urls import path
from . import views


urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('internships/new/', views.internship_request_create, name='internship_request_create'),
    path('internships/<int:pk>/review/', views.review_internship_request, name='review_internship_request'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('users/<int:user_id>/role/', views.assign_user_role, name='assign_user_role'),

    path(
        'lecturer/',
        views.lecturer_dashboard,
        name='lecturer_dashboard'
    ),
]
