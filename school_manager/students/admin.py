from django.contrib import admin
from .models import Student, Teacher

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'age', 'national_code', 'city', 'gender']
    list_filter = ['gender', 'city']
    search_fields = ['first_name', 'last_name', 'national_code', 'city']
    
    fieldsets = (
        (None, {
            'fields': ('first_name', 'last_name', 'national_code', 'age', 'gender')
        }),
        ('شهر', {
            'fields': ('city',)
        }),
        ('اطلاعات تماس', {
            'fields': ('phone_number', 'address'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Teacher)  
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['user', 'subject', 'experience_years', 'phone_number']
    list_filter = ['subject', 'access_level']
    search_fields = ['user__first_name', 'user__last_name', 'subject']
    
    fieldsets = (
        (None, {
            'fields': ('user', 'access_level')
        }),
        ('اطلاعات تدریس', {
            'fields': ('subject', 'experience_years')
        }),
        ('اطلاعات تماس', {
            'fields': ('phone_number', 'bio')
        }),
    )