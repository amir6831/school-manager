from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.teacher_login, name='teacher_login'),
    path('logout/', views.teacher_logout, name='teacher_logout'),
    path('dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('students/', views.teacher_student_list, name='teacher_student_list'),
    path('students/add/', views.add_student, name='add_student'),  # این خط باید باشه
    path('profile/', views.teacher_profile, name='teacher_profile'),
    path('statistics/', views.teacher_statistics, name='teacher_statistics'),
    path('boys/', views.teacher_boys, name='teacher_boys'),
    path('girls/', views.teacher_girls, name='teacher_girls'),
    path('homework/', views.teacher_homework, name='teacher_homework'),
    path('homework/add/', views.add_homework, name='add_homework'),
    path('homework/delete/<int:homework_id>/', views.delete_homework, name='delete_homework'),
    path('homework/toggle/<int:homework_id>/', views.toggle_homework, name='toggle_homework'),
    path('students/edit/<int:student_id>/', views.edit_student, name='edit_student'),
    path('students/delete/<int:student_id>/', views.delete_student, name='delete_student'),
]
