from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, InternshipRequest


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('University Information', {
            'fields': ('student_id', 'faculty')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('University Information', {
            'fields': ('student_id', 'faculty')
        }),
    )

    list_display = (
        'username',
        'email',
        'student_id',
        'faculty',
        'is_staff',
    )


@admin.register(InternshipRequest)
class InternshipRequestAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'position', 'student', 'status', 'reviewer', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('company_name', 'position', 'student__username', 'student__student_id')
    readonly_fields = ('created_at', 'updated_at')
