from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class School(models.Model):
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=190, unique=True)
    region = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=120, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class AgendaProject(models.Model):
    class Category(models.TextChoices):
        SCHOOLS = "schools", "Schools"
        LEARNING = "learning", "Learning"
        EVENTS = "events", "Events"

    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    category = models.CharField(max_length=16, choices=Category.choices)
    summary = models.CharField(max_length=300)
    details = models.TextField()
    activities = models.TextField(help_text="Enter one activity per line.")
    cover_image = models.ImageField(
        upload_to="agenda/projects/covers/%Y/%m/",
        blank=True,
        help_text="Upload an image to replace the built-in cover. Clear it to restore the placeholder.",
    )
    placeholder_image = models.CharField(max_length=180, blank=True, editable=False)
    cover_alt_text = models.CharField(max_length=240)
    position = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = "agenda project"
        verbose_name_plural = "agenda projects"

    def __str__(self):
        return self.title

    @property
    def activity_items(self):
        return [item.strip() for item in self.activities.splitlines() if item.strip()]


class AgendaProjectImage(models.Model):
    project = models.ForeignKey(
        AgendaProject,
        on_delete=models.CASCADE,
        related_name="gallery_images",
    )
    image = models.ImageField(
        upload_to="agenda/projects/gallery/%Y/%m/",
        blank=True,
        help_text="Upload an image to replace the gallery placeholder. Clear it to restore the placeholder.",
    )
    placeholder_image = models.CharField(max_length=180, blank=True, editable=False)
    alt_text = models.CharField(max_length=240)
    caption = models.CharField(max_length=160)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]
        verbose_name = "project image"
        verbose_name_plural = "Project images"

    def __str__(self):
        return f"{self.project}: {self.caption}"


class User(AbstractUser):
    class Role(models.TextChoices):
        LEARNER = "learner", "Learner"
        INSTRUCTOR = "instructor", "Instructor"
        SCHOOL_ADMIN = "school_admin", "School administrator"
        PLATFORM_ADMIN = "platform_admin", "Platform administrator"

    role = models.CharField(max_length=24, choices=Role.choices, default=Role.LEARNER)
    school = models.ForeignKey(
        School,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="members",
    )

    class Meta:
        indexes = [models.Index(fields=["school", "role"], name="user_school_role")]


class Resource(models.Model):
    class Format(models.TextChoices):
        TEXTBOOK = "textbook", "Textbook"
        STUDY_GUIDE = "study_guide", "Study guide"
        RESEARCH = "research", "Research"
        PRACTICE = "practice", "Practice set"
        VIDEO = "video", "Video lesson"

    class Level(models.TextChoices):
        KG = "kg", "Kindergarten"
        PRIMARY = "primary", "Primary"
        JHS = "jhs", "JHS"
        SHS = "shs", "SHS"
        TERTIARY = "tertiary", "Tertiary"
        ALL = "all", "All levels"

    title = models.CharField(max_length=240)
    slug = models.SlugField(max_length=250, unique=True)
    description = models.TextField()
    content = models.TextField(blank=True)
    subject = models.CharField(max_length=120, db_index=True)
    educational_levels = models.ManyToManyField("ResourceLevel", related_name="resources")
    resource_format = models.CharField(max_length=20, choices=Format.choices)
    license_name = models.CharField(max_length=160, blank=True)
    license_url = models.URLField(blank=True)
    is_open_access = models.BooleanField(default=False)
    is_free = models.BooleanField(default=True)
    cover_image = models.ImageField(upload_to="resources/covers/%Y/%m/", blank=True)
    file = models.FileField(upload_to="resources/%Y/%m/", blank=True)
    video_url = models.URLField(blank=True)
    is_approved = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="contributed_resources",
    )
    school = models.ForeignKey(
        School,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="resources",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]
        indexes = [
            models.Index(fields=["is_approved", "subject"], name="resource_ok_subject"),
            models.Index(fields=["is_approved", "resource_format"], name="resource_ok_format"),
        ]

    def __str__(self):
        return self.title


class ResourceLevel(models.Model):
    code = models.CharField(max_length=16, choices=Resource.Level.choices, unique=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.get_code_display()


class CurriculumFramework(models.Model):
    class Level(models.TextChoices):
        KG = "kg", "Kindergarten"
        PRIMARY = "primary", "Primary"
        JHS = "jhs", "JHS"
        SHS = "shs", "SHS"

    level = models.CharField(max_length=12, choices=Level.choices, unique=True)
    name = models.CharField(max_length=180)
    version = models.CharField(max_length=80, blank=True)
    official_url = models.URLField()
    position = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position"]

    def __str__(self):
        return self.name


class CurriculumGrade(models.Model):
    framework = models.ForeignKey(
        CurriculumFramework,
        on_delete=models.CASCADE,
        related_name="grades",
    )
    code = models.CharField(max_length=12)
    name = models.CharField(max_length=80)
    source_url = models.URLField(blank=True)
    position = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["framework", "code"], name="unique_curriculum_grade"),
        ]

    def __str__(self):
        return f"{self.name} — {self.framework.name}"


class CurriculumSubject(models.Model):
    grade = models.ForeignKey(
        CurriculumGrade,
        on_delete=models.CASCADE,
        related_name="subjects",
    )
    name = models.CharField(max_length=140)
    catalogue_subject = models.CharField(max_length=120, blank=True)
    source_url = models.URLField(blank=True)
    resources = models.ManyToManyField(
        Resource,
        blank=True,
        related_name="curriculum_subjects",
    )
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["position", "name"]
        constraints = [
            models.UniqueConstraint(fields=["grade", "name"], name="unique_grade_curriculum_subject"),
        ]

    def __str__(self):
        return f"{self.name} — {self.grade}"


class CurriculumIndicator(models.Model):
    subject = models.ForeignKey(
        CurriculumSubject,
        on_delete=models.CASCADE,
        related_name="indicators",
    )
    strand = models.CharField(max_length=180)
    sub_strand = models.CharField(max_length=180, blank=True)
    standard_code = models.CharField(max_length=60, blank=True)
    indicator_code = models.CharField(max_length=60, blank=True)
    statement = models.TextField()
    source_url = models.URLField(blank=True)
    resources = models.ManyToManyField(
        Resource,
        blank=True,
        related_name="curriculum_indicators",
    )
    position = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return f"{self.indicator_code or self.strand} — {self.subject}"


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
        ALL = "all", "All levels"

    title = models.CharField(max_length=240)
    slug = models.SlugField(max_length=250, unique=True)
    description = models.TextField()
    subject = models.CharField(max_length=120, db_index=True)
    level = models.CharField(max_length=16, choices=Level.choices, default=Level.ALL)
    is_published = models.BooleanField(default=False)
    price_ghs = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="taught_courses",
    )
    school = models.ForeignKey(
        School,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="courses",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]
        indexes = [
            models.Index(fields=["is_published", "subject"], name="course_pub_subject"),
            models.Index(fields=["is_published", "level"], name="course_pub_level"),
        ]

    def __str__(self):
        return self.title


class CourseLesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    summary = models.CharField(max_length=300, blank=True)
    content = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    position = models.PositiveIntegerField(default=0)
    duration_minutes = models.PositiveSmallIntegerField(default=0)
    is_preview = models.BooleanField(default=False)

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(fields=["course", "position"], name="unique_course_lesson_position"),
        ]

    def __str__(self):
        return f"{self.course}: {self.title}"


class CourseMaterial(models.Model):
    class Type(models.TextChoices):
        FILE = "file", "File"
        LINK = "link", "Web link"
        VIDEO = "video", "Video link"

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="materials")
    lesson = models.ForeignKey(
        CourseLesson,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="materials",
    )
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=300, blank=True)
    material_type = models.CharField(max_length=12, choices=Type.choices)
    url = models.URLField(blank=True)
    file = models.FileField(upload_to="course_materials/%Y/%m/", blank=True)
    is_preview = models.BooleanField(default=False)
    position = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["position", "id"]

    def clean(self):
        errors = {}
        if self.lesson_id and self.course_id and self.lesson.course_id != self.course_id:
            errors["lesson"] = "Select a lesson from this course."
        if self.material_type == self.Type.FILE:
            if not self.file:
                errors["file"] = "Upload a file for file materials."
            if self.url:
                errors["url"] = "File materials should not have a web link."
        else:
            if not self.url:
                errors["url"] = "Provide a web link for link and video materials."
            if self.file:
                errors["file"] = "Link and video materials should not include an uploaded file."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.title} — {self.course}"


class CourseQuiz(models.Model):
    course = models.OneToOneField(Course, on_delete=models.CASCADE, related_name="quiz")
    title = models.CharField(max_length=180, default="Course practice test")
    questions = models.JSONField(default=list)
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — {self.course}"


class CourseQuizAttempt(models.Model):
    quiz = models.ForeignKey(CourseQuiz, on_delete=models.CASCADE, related_name="attempts")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="course_quiz_attempts",
    )
    answers = models.JSONField(default=dict)
    score = models.PositiveSmallIntegerField()
    total = models.PositiveSmallIntegerField()
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-attempted_at"]
        indexes = [models.Index(fields=["user", "quiz"], name="quiz_attempt_user")]

    def __str__(self):
        return f"{self.user} — {self.quiz} ({self.score}/{self.total})"


class Enrollment(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-enrolled_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "course"], name="unique_user_course_enrollment"),
        ]
        indexes = [models.Index(fields=["user", "status"], name="enrollment_user_status")]

    def __str__(self):
        return f"{self.user} — {self.course}"


class CoursePayment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCESSFUL = "successful", "Successful"
        FAILED = "failed", "Failed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_payments",
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="payments",
    )
    reference = models.CharField(max_length=100, unique=True)
    amount_kobo = models.PositiveIntegerField()
    currency = models.CharField(max_length=3, default="GHS")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["user", "status"], name="course_payment_user_status")]

    def __str__(self):
        return f"{self.reference} — {self.get_status_display()}"


class LessonProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey(CourseLesson, on_delete=models.CASCADE, related_name="progress_records")
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "lesson"], name="unique_user_lesson_progress"),
        ]
        indexes = [models.Index(fields=["user", "completed_at"], name="lesson_progress_user")]


class ResourceBookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="resource_bookmarks")
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name="bookmarks")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "resource"], name="unique_user_resource_bookmark"),
        ]
        indexes = [models.Index(fields=["user", "created_at"], name="bookmark_user_created")]

    def __str__(self):
        return f"{self.user} — {self.resource}"
