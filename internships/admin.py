from django.contrib import admin

from .models import InternshipRequest, StudentProfile

@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'position', 'student', 'start_date', 'end_date', 'status', 'reviewer', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('company_name', 'position', 'student__username', 'student__student_id')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'user', 'gpa', 'major')