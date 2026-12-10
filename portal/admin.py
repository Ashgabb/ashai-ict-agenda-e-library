from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.templatetags.static import static
from django.utils.html import format_html

from .models import (
    AgendaProject,
    AgendaProjectImage,
    Course,
    CourseLesson,
    CourseMaterial,
    CoursePayment,
    CourseQuiz,
    CourseQuizAttempt,
    Enrollment,
    CurriculumFramework,
    CurriculumGrade,
    CurriculumIndicator,
    CurriculumSubject,
    LessonProgress,
    Resource,
    ResourceBookmark,
    School,
    User,
)


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "email", "role", "school", "is_staff", "is_active")
    list_filter = ("role", "school", "is_staff", "is_active")
    search_fields = ("username", "email", "first_name", "last_name", "school__name")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Platform access", {"fields": ("role", "school")}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Platform access", {"fields": ("role", "school")}),
    )


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "region", "district", "is_active", "created_at")
    list_filter = ("region", "is_active")
    search_fields = ("name", "region", "district")
    prepopulated_fields = {"slug": ("name",)}


class AgendaProjectImageInline(admin.TabularInline):
    model = AgendaProjectImage
    extra = 1
    fields = ("caption", "alt_text", "image", "preview", "position")
    readonly_fields = ("preview",)
    ordering = ("position", "id")

    @admin.display(description="Current image")
    def preview(self, obj):
        if not obj:
            return "Save the project to add images."
        image_url = obj.image.url if obj.image else (
            static(obj.placeholder_image) if obj.placeholder_image else ""
        )
        if not image_url:
            return "No image selected."
        return format_html(
            '<img src="{}" alt="" style="max-width: 180px; max-height: 100px; object-fit: contain;">',
            image_url,
        )


@admin.register(AgendaProject)
class AgendaProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "position", "is_active", "updated_at")
    list_filter = ("category", "is_active")
    search_fields = ("title", "summary", "details")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("cover_preview", "updated_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "position", "is_active")}),
        ("Project details", {"fields": ("summary", "details", "activities")}),
        ("Cover image", {"fields": ("cover_image", "cover_preview", "cover_alt_text")}),
        ("Record details", {"fields": ("updated_at",)}),
    )
    inlines = [AgendaProjectImageInline]

    @admin.display(description="Current cover")
    def cover_preview(self, obj):
        if not obj:
            return "Save the project to add a cover."
        image_url = obj.cover_image.url if obj.cover_image else (
            static(obj.placeholder_image) if obj.placeholder_image else ""
        )
        if not image_url:
            return "No image selected."
        return format_html(
            '<img src="{}" alt="" style="max-width: 240px; max-height: 150px; object-fit: contain;">',
            image_url,
        )


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "display_educational_levels", "resource_format", "is_approved", "is_free")
    list_filter = ("is_approved", "is_free", "is_open_access", "educational_levels", "resource_format", "school")
    search_fields = ("title", "description", "subject", "license_name")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("educational_levels",)
    readonly_fields = ("created_at", "updated_at")

    @admin.display(description="Educational levels")
    def display_educational_levels(self, obj):
        return " · ".join(level.get_code_display() for level in obj.educational_levels.all()) or "—"


class CurriculumGradeInline(admin.TabularInline):
    model = CurriculumGrade
    extra = 0
    ordering = ("position",)


@admin.register(CurriculumFramework)
class CurriculumFrameworkAdmin(admin.ModelAdmin):
    list_display = ("name", "level", "version", "official_url")
    list_filter = ("level",)
    inlines = [CurriculumGradeInline]


class CurriculumSubjectInline(admin.TabularInline):
    model = CurriculumSubject
    extra = 0
    ordering = ("position", "name")


@admin.register(CurriculumGrade)
class CurriculumGradeAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "framework", "position")
    list_filter = ("framework__level", "framework")
    search_fields = ("name", "code", "framework__name")
    inlines = [CurriculumSubjectInline]


class CurriculumIndicatorInline(admin.TabularInline):
    model = CurriculumIndicator
    extra = 0
    ordering = ("position",)


@admin.register(CurriculumSubject)
class CurriculumSubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "grade", "position")
    list_filter = ("grade__framework__level", "grade")
    search_fields = ("name", "grade__name", "grade__framework__name")
    filter_horizontal = ("resources",)
    inlines = [CurriculumIndicatorInline]


@admin.register(CurriculumIndicator)
class CurriculumIndicatorAdmin(admin.ModelAdmin):
    list_display = ("subject", "strand", "indicator_code", "position")
    list_filter = ("subject__grade__framework__level", "strand")
    search_fields = ("subject__name", "strand", "sub_strand", "statement", "indicator_code")
    filter_horizontal = ("resources",)


class CourseLessonInline(admin.TabularInline):
    model = CourseLesson
    extra = 0
    ordering = ("position",)


class CourseMaterialInline(admin.TabularInline):
    model = CourseMaterial
    extra = 0
    ordering = ("position", "id")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "subject", "level", "instructor", "is_published", "price_ghs")
    list_filter = ("is_published", "level", "subject", "school")
    search_fields = ("title", "description", "subject", "instructor__username")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CourseLessonInline, CourseMaterialInline]


@admin.register(CourseMaterial)
class CourseMaterialAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "lesson", "material_type", "is_preview", "position")
    list_filter = ("material_type", "is_preview", "course")
    search_fields = ("title", "description", "course__title", "lesson__title")


@admin.register(CourseQuiz)
class CourseQuizAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "generated_at")
    search_fields = ("title", "course__title")
    readonly_fields = ("course", "title", "questions", "generated_at")
    fields = readonly_fields

    def has_add_permission(self, request):
        return False


@admin.register(CourseQuizAttempt)
class CourseQuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "quiz", "score", "total", "attempted_at")
    list_filter = ("attempted_at",)
    search_fields = ("user__username", "quiz__course__title")
    readonly_fields = ("quiz", "user", "answers", "score", "total", "attempted_at")
    fields = readonly_fields

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("user", "course", "status", "enrolled_at", "completed_at")
    list_filter = ("status", "enrolled_at")
    search_fields = ("user__username", "user__email", "course__title")
    readonly_fields = ("user", "course", "enrolled_at", "completed_at")


@admin.register(CoursePayment)
class CoursePaymentAdmin(admin.ModelAdmin):
    list_display = ("reference", "user", "course", "amount_kobo", "currency", "status", "created_at", "paid_at")
    list_filter = ("status", "currency", "created_at")
    search_fields = ("reference", "user__username", "course__title")
    readonly_fields = (
        "user",
        "course",
        "reference",
        "amount_kobo",
        "currency",
        "status",
        "created_at",
        "updated_at",
        "paid_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "lesson", "completed_at")
    list_filter = ("completed_at",)
    search_fields = ("user__username", "lesson__title", "lesson__course__title")
    readonly_fields = ("user", "lesson", "completed_at")


@admin.register(ResourceBookmark)
class ResourceBookmarkAdmin(admin.ModelAdmin):
    list_display = ("user", "resource", "created_at")
    search_fields = ("user__username", "resource__title")
    readonly_fields = ("user", "resource", "created_at")
