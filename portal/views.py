import json
import logging
import uuid
from functools import wraps
from urllib.parse import quote, urlsplit

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import connection, transaction
from django.db.models import Count, Prefetch, Q
from django.http import (
    FileResponse,
    HttpResponse,
    HttpResponseBadRequest,
    HttpResponseForbidden,
    JsonResponse,
)
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .forms import PaymentEmailForm, RegistrationForm
from .models import (
    AgendaProject,
    Course,
    CourseLesson,
    CourseMaterial,
    CoursePayment,
    CourseQuiz,
    CourseQuizAttempt,
    CurriculumFramework,
    CurriculumGrade,
    CurriculumSubject,
    Enrollment,
    LessonProgress,
    Resource,
    ResourceBookmark,
    User,
)
from .payments import (
    PaystackConfigurationError,
    PaystackRequestError,
    paystack_request,
    valid_paystack_signature,
)
from .quizzes import (
    QuizConfigurationError,
    QuizGenerationError,
    build_lesson_source,
    generate_course_quiz,
)


logger = logging.getLogger(__name__)


@ensure_csrf_cookie
def home(request):
    agenda_projects = AgendaProject.objects.filter(is_active=True).prefetch_related(
        "gallery_images"
    )
    project_data = []
    for project in agenda_projects:
        gallery = []
        for image in project.gallery_images.all():
            image_url = image.image.url if image.image else (
                static(image.placeholder_image) if image.placeholder_image else ""
            )
            if image_url:
                gallery.append(
                    {
                        "url": image_url,
                        "alt": image.alt_text,
                        "caption": image.caption,
                    }
                )
        cover_url = project.cover_image.url if project.cover_image else (
            static(project.placeholder_image) if project.placeholder_image else ""
        )
        project_data.append(
            {
                "title": project.title,
                "slug": project.slug,
                "category": project.category,
                "summary": project.summary,
                "details": project.details,
                "activities": project.activity_items,
                "cover_url": cover_url,
                "cover_alt_text": project.cover_alt_text,
                "position": project.position,
                "gallery": gallery,
            }
        )
    return render(
        request,
        "ashai_home.html",
        {
            "agenda_projects_json": {
                "projects": project_data,
                "e_library_url": reverse("e-library"),
            }
        },
    )


@ensure_csrf_cookie
def e_library(request):
    return render(request, "index.html")


def register(request):
    next_url = request.POST.get("next") or request.GET.get("next") or reverse("home")
    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = reverse("home")

    if request.user.is_authenticated:
        return redirect(next_url)

    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return redirect(next_url)
    return render(request, "accounts/register.html", {"form": form, "next": next_url})


@login_required
def account_profile(request):
    enrollments = request.user.enrollments.select_related("course").all()
    return render(request, "accounts/profile.html", {"enrollments": enrollments})


@login_required
def course_learning(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    if not Enrollment.objects.filter(user=request.user, course=course).exists():
        return HttpResponseForbidden("Enrol in this course to access its lessons and materials.")

    lessons = list(
        course.lessons.prefetch_related("materials").order_by("position", "id")
    )
    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            user=request.user,
            lesson__course=course,
        ).values_list("lesson_id", flat=True)
    )
    return render(
        request,
        "courses/learning.html",
        {
            "course": course,
            "lessons": lessons,
            "completed_lesson_ids": completed_lesson_ids,
            "course_materials": course.materials.filter(lesson__isnull=True),
        },
    )


def course_material_download(request, slug, material_id):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    material = get_object_or_404(
        CourseMaterial,
        pk=material_id,
        course=course,
        material_type=CourseMaterial.Type.FILE,
    )
    if not material.is_preview and (
        not request.user.is_authenticated
        or not Enrollment.objects.filter(user=request.user, course=course).exists()
    ):
        return HttpResponseForbidden("Enrol in this course to access its materials.")
    if not material.file:
        return HttpResponse("The course file is unavailable.", status=404)
    filename = material.file.name.rsplit("/", 1)[-1]
    return FileResponse(material.file.open("rb"), as_attachment=True, filename=filename)


def deny_direct_course_media(request, path):
    return HttpResponse(status=404)


def api_authenticated(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "authentication_required"}, status=401)
        return view(request, *args, **kwargs)

    return wrapped


def _resource_json(resource, include_content=False):
    file_url = resource.file.url if resource.file else None
    cover_image_url = resource.cover_image.url if resource.cover_image else None
    is_pdf = bool(resource.file and resource.file.name.lower().endswith(".pdf"))
    educational_levels = list(resource.educational_levels.all())
    level_codes = [level.code for level in educational_levels]
    level_labels = [level.get_code_display() for level in educational_levels]
    data = {
        "id": resource.pk,
        "title": resource.title,
        "slug": resource.slug,
        "description": resource.description,
        "subject": resource.subject,
        "educational_level": level_codes[0] if len(level_codes) == 1 else None,
        "educational_levels": level_codes,
        "level_label": " · ".join(level_labels) or "All levels",
        "resource_type": resource.resource_format,
        "type_label": resource.get_resource_format_display(),
        "license_name": resource.license_name,
        "license_url": resource.license_url,
        "is_open_access": resource.is_open_access,
        "cover_image_url": cover_image_url,
        "download_url": file_url,
        "is_pdf": is_pdf,
        "read_url": (
            reverse("resource-pdf-read", kwargs={"slug": resource.slug})
            if is_pdf
            else None
        ),
        "video_url": resource.video_url,
        "updated_at": resource.updated_at.isoformat(),
    }
    if include_content:
        data["content"] = resource.content
    return data


def _course_material_preview_json(material, course_slug):
    if material.material_type == CourseMaterial.Type.FILE:
        url = reverse(
            "course-material-download",
            kwargs={"slug": course_slug, "material_id": material.pk},
        )
    else:
        url = material.url
    return {
        "id": material.pk,
        "title": material.title,
        "description": material.description,
        "material_type": material.material_type,
        "url": url,
    }


def _course_json(course, include_lessons=False):
    data = {
        "id": course.pk,
        "title": course.title,
        "slug": course.slug,
        "description": course.description,
        "subject": course.subject,
        "level": course.level,
        "level_label": course.get_level_display(),
        "price_ghs": str(course.price_ghs),
        "is_paid": course.price_ghs > 0,
        "lesson_count": course.lesson_count,
        "instructor": course.instructor.get_full_name() or course.instructor.username if course.instructor else None,
    }
    if include_lessons:
        data["lessons"] = [
            {
                "id": lesson.pk,
                "title": lesson.title,
                "summary": lesson.summary,
                "duration_minutes": lesson.duration_minutes,
                "is_preview": lesson.is_preview,
                "materials": [
                    _course_material_preview_json(material, course.slug)
                    for material in lesson.materials.all()
                    if material.is_preview
                ],
            }
            for lesson in course.lessons.all()
        ]
        data["materials"] = [
            _course_material_preview_json(material, course.slug)
            for material in course.materials.all()
            if material.is_preview and material.lesson_id is None
        ]
    return data


def _paginated_response(request, queryset, serializer):
    try:
        page_size = int(request.GET.get("page_size", "20"))
        page_number = int(request.GET.get("page", "1"))
    except ValueError:
        return JsonResponse({"error": "page_and_page_size_must_be_integers"}, status=400)
    if page_size < 1 or page_number < 1:
        return JsonResponse({"error": "page_and_page_size_must_be_positive"}, status=400)

    page_size = min(page_size, 100)
    paginator = Paginator(queryset, page_size)
    if page_number > paginator.num_pages:
        return JsonResponse({"error": "page_out_of_range", "pages": paginator.num_pages}, status=400)
    page = paginator.page(page_number)
    return JsonResponse(
        {
            "count": paginator.count,
            "page": page.number,
            "page_size": page_size,
            "pages": paginator.num_pages,
            "results": [serializer(item) for item in page.object_list],
        }
    )


@require_GET
def resource_list(request):
    queryset = Resource.objects.filter(is_approved=True, is_free=True).prefetch_related("educational_levels")
    subject = request.GET.get("subject", "").strip()
    level = request.GET.get("level", "").strip()
    resource_format = request.GET.get("type", "").strip()
    query = request.GET.get("search", "").strip()[:120]

    valid_levels = {choice for choice, _ in Resource.Level.choices}
    valid_formats = {choice for choice, _ in Resource.Format.choices}
    if level and level not in valid_levels:
        return JsonResponse({"error": "invalid_educational_level"}, status=400)
    if resource_format and resource_format not in valid_formats:
        return JsonResponse({"error": "invalid_resource_type"}, status=400)

    if subject:
        queryset = queryset.filter(subject__iexact=subject)
    if level:
        queryset = queryset.filter(
            Q(educational_levels__code=level)
            | Q(educational_levels__code=Resource.Level.ALL)
        ).distinct()
    if resource_format:
        queryset = queryset.filter(resource_format=resource_format)
    if query:
        if connection.vendor == "postgresql":
            from django.contrib.postgres.search import SearchQuery, SearchVector

            search_document = SearchVector("title", "subject", "description", config="simple")
            queryset = queryset.annotate(search_document=search_document).filter(
                search_document=SearchQuery(query, config="simple", search_type="websearch")
            )
        else:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(subject__icontains=query)
                | Q(description__icontains=query)
            )

    return _paginated_response(request, queryset.order_by("title"), _resource_json)


@require_GET
def resource_detail(request, slug):
    resource = get_object_or_404(
        Resource.objects.prefetch_related("educational_levels"),
        slug=slug,
        is_approved=True,
        is_free=True,
    )
    return JsonResponse(_resource_json(resource, include_content=True))


@require_GET
@xframe_options_sameorigin
def resource_pdf_read(request, slug):
    resource = get_object_or_404(
        Resource,
        slug=slug,
        is_approved=True,
        is_free=True,
    )
    if not resource.file or not resource.file.name.lower().endswith(".pdf"):
        return HttpResponse(status=404)
    filename = resource.file.name.rsplit("/", 1)[-1]
    return FileResponse(
        resource.file.open("rb"),
        as_attachment=False,
        filename=filename,
        content_type="application/pdf",
    )


@require_GET
def course_list(request):
    queryset = Course.objects.filter(is_published=True).select_related("instructor").annotate(
        lesson_count=Count("lessons", distinct=True)
    )
    subject = request.GET.get("subject", "").strip()
    level = request.GET.get("level", "").strip()
    query = request.GET.get("search", "").strip()[:120]

    valid_levels = {choice for choice, _ in Course.Level.choices}
    if level and level not in valid_levels:
        return JsonResponse({"error": "invalid_course_level"}, status=400)
    if subject:
        queryset = queryset.filter(subject__iexact=subject)
    if level:
        queryset = queryset.filter(Q(level=level) | Q(level=Course.Level.ALL))
    if query:
        if connection.vendor == "postgresql":
            from django.contrib.postgres.search import SearchQuery, SearchVector

            search_document = SearchVector("title", "subject", "description", config="simple")
            queryset = queryset.annotate(search_document=search_document).filter(
                search_document=SearchQuery(query, config="simple", search_type="websearch")
            )
        else:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(subject__icontains=query)
                | Q(description__icontains=query)
            )

    return _paginated_response(request, queryset.order_by("title"), _course_json)


@require_GET
def course_detail(request, slug):
    course = get_object_or_404(
        Course.objects.filter(is_published=True)
        .select_related("instructor")
        .prefetch_related("materials", "lessons__materials")
        .annotate(lesson_count=Count("lessons", distinct=True)),
        slug=slug,
    )
    return JsonResponse(_course_json(course, include_lessons=True))


@login_required(login_url="register")
@require_http_methods(["GET", "POST"])
def course_checkout(request, slug):
    course = get_object_or_404(
        Course.objects.filter(is_published=True, price_ghs__gt=0)
        .select_related("instructor")
        .annotate(lesson_count=Count("lessons", distinct=True)),
        slug=slug,
    )
    if Enrollment.objects.filter(user=request.user, course=course).exists():
        return render(
            request,
            "payments/checkout.html",
            {"course": course, "already_enrolled": True},
        )

    email_form = None
    customer_email = request.user.email.strip()
    if not customer_email:
        email_form = PaymentEmailForm(request.POST if request.method == "POST" else None)
        if request.method == "POST":
            if not email_form.is_valid():
                return render(
                    request,
                    "payments/checkout.html",
                    {"course": course, "email_form": email_form},
                    status=400,
                )
            customer_email = email_form.cleaned_data["email"]
            request.user.email = customer_email
            request.user.save(update_fields=["email"])

    if request.method == "GET":
        return render(
            request,
            "payments/checkout.html",
            {"course": course, "email_form": email_form},
        )

    if not settings.PAYSTACK_SECRET_KEY:
        return render(
            request,
            "payments/checkout.html",
            {
                "course": course,
                "email_form": email_form,
                "error_message": "Secure checkout is not configured yet. Please try again later.",
            },
            status=503,
        )

    amount_kobo = int(course.price_ghs * 100)
    if amount_kobo < 1:
        return HttpResponseBadRequest("Course price must be greater than zero.")

    payment = CoursePayment.objects.create(
        user=request.user,
        course=course,
        reference=uuid.uuid4().hex,
        amount_kobo=amount_kobo,
        currency=settings.PAYSTACK_CURRENCY,
    )
    callback_url = request.build_absolute_uri(reverse("paystack-callback"))
    try:
        transaction_data = paystack_request(
            "/transaction/initialize",
            method="POST",
            payload={
                "email": customer_email,
                "amount": amount_kobo,
                "currency": payment.currency,
                "reference": payment.reference,
                "callback_url": callback_url,
                "metadata": {
                    "payment_id": payment.pk,
                    "course_id": course.pk,
                    "user_id": request.user.pk,
                },
            },
        )
    except (PaystackConfigurationError, PaystackRequestError):
        payment.status = CoursePayment.Status.FAILED
        payment.save(update_fields=["status", "updated_at"])
        logger.exception("Could not initialize Paystack checkout.")
        return render(
            request,
            "payments/checkout.html",
            {
                "course": course,
                "email_form": email_form,
                "error_message": "Paystack could not start checkout. Please try again.",
            },
            status=502,
        )

    authorization_url = transaction_data.get("authorization_url")
    authorization_host = (
        urlsplit(authorization_url)
        if isinstance(authorization_url, str)
        else None
    )
    if (
        transaction_data.get("reference") != payment.reference
        or authorization_host is None
        or authorization_host.scheme != "https"
        or authorization_host.hostname != "checkout.paystack.com"
    ):
        payment.status = CoursePayment.Status.FAILED
        payment.save(update_fields=["status", "updated_at"])
        logger.error("Paystack returned an invalid checkout response.")
        return render(
            request,
            "payments/checkout.html",
            {
                "course": course,
                "email_form": email_form,
                "error_message": "Paystack returned an invalid checkout link. Please try again.",
            },
            status=502,
        )

    return redirect(authorization_url)


def _complete_course_payment(payment, transaction_data):
    raw_amount = transaction_data.get("amount")
    if isinstance(raw_amount, bool) or not isinstance(raw_amount, (int, str)):
        return False
    try:
        amount = int(raw_amount)
    except (TypeError, ValueError):
        return False

    if (
        transaction_data.get("status") != "success"
        or transaction_data.get("reference") != payment.reference
        or transaction_data.get("currency") != payment.currency
        or amount != payment.amount_kobo
    ):
        return False

    with transaction.atomic():
        locked_payment = CoursePayment.objects.select_for_update().select_related(
            "user",
            "course",
        ).get(pk=payment.pk)
        if locked_payment.status == CoursePayment.Status.SUCCESSFUL:
            return True

        locked_payment.status = CoursePayment.Status.SUCCESSFUL
        locked_payment.paid_at = timezone.now()
        locked_payment.save(update_fields=["status", "paid_at", "updated_at"])
        Enrollment.objects.get_or_create(
            user=locked_payment.user,
            course=locked_payment.course,
        )
    return True


@require_GET
def paystack_callback(request):
    reference = (request.GET.get("reference") or request.GET.get("trxref") or "").strip()
    if not reference:
        return render(
            request,
            "payments/result.html",
            {"payment_status": "failed", "message": "No payment reference was provided."},
            status=400,
        )

    payment = get_object_or_404(
        CoursePayment.objects.select_related("course"),
        reference=reference,
    )
    if payment.status == CoursePayment.Status.SUCCESSFUL:
        return render(
            request,
            "payments/result.html",
            {"payment_status": "successful", "course": payment.course},
        )

    try:
        transaction_data = paystack_request(
            f"/transaction/verify/{quote(reference, safe='')}"
        )
    except (PaystackConfigurationError, PaystackRequestError):
        logger.exception("Could not verify Paystack payment.")
        return render(
            request,
            "payments/result.html",
            {
                "payment_status": "pending",
                "course": payment.course,
                "message": "We could not confirm the transaction yet. Please do not pay again; check your account shortly.",
            },
            status=503,
        )

    if _complete_course_payment(payment, transaction_data):
        return render(
            request,
            "payments/result.html",
            {"payment_status": "successful", "course": payment.course},
        )

    if transaction_data.get("status") in {"failed", "abandoned"}:
        payment.status = CoursePayment.Status.FAILED
        payment.save(update_fields=["status", "updated_at"])
        payment_status = "failed"
        message = "The payment was not completed. You have not been enrolled."
    else:
        payment_status = "pending"
        message = "We could not confirm this payment. Please do not pay again; contact support if your account is charged."

    return render(
        request,
        "payments/result.html",
        {
            "payment_status": payment_status,
            "course": payment.course,
            "message": message,
        },
    )


@csrf_exempt
@require_POST
def paystack_webhook(request):
    signature = request.headers.get("x-paystack-signature", "")
    if not valid_paystack_signature(request.body, signature):
        return HttpResponseForbidden("Invalid Paystack signature.")

    try:
        event = json.loads(request.body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return HttpResponseBadRequest("Invalid JSON payload.")

    if not isinstance(event, dict):
        return HttpResponseBadRequest("Invalid event payload.")
    if event.get("event") != "charge.success":
        return HttpResponse(status=200)

    transaction_data = event.get("data")
    if not isinstance(transaction_data, dict):
        return HttpResponseBadRequest("Missing transaction data.")
    reference = transaction_data.get("reference")
    if not isinstance(reference, str) or not reference:
        return HttpResponseBadRequest("Missing payment reference.")

    payment = CoursePayment.objects.filter(reference=reference).first()
    if payment is None:
        return HttpResponse(status=404)
    if not _complete_course_payment(payment, transaction_data):
        return HttpResponseBadRequest("Transaction details do not match.")
    return HttpResponse(status=200)


@require_GET
def curriculum_list(request):
    level = request.GET.get("level", "").strip()
    valid_levels = {choice for choice, _ in CurriculumFramework.Level.choices}
    if level and level not in valid_levels:
        return JsonResponse({"error": "invalid_curriculum_level"}, status=400)

    frameworks = CurriculumFramework.objects.all()
    if level:
        frameworks = frameworks.filter(level=level)
    grades = CurriculumGrade.objects.annotate(subject_count=Count("subjects", distinct=True))

    return JsonResponse(
        {
            "frameworks": [
                {
                    "level": framework.level,
                    "level_label": framework.get_level_display(),
                    "name": framework.name,
                    "version": framework.version,
                    "official_url": framework.official_url,
                    "grades": [
                        {
                            "id": grade.pk,
                            "code": grade.code,
                            "name": grade.name,
                            "source_url": grade.source_url or framework.official_url,
                            "subject_count": grade.subject_count,
                        }
                        for grade in framework.grades.all()
                    ],
                }
                for framework in frameworks.prefetch_related(Prefetch("grades", queryset=grades))
            ]
        }
    )


@require_GET
def curriculum_grade_detail(request, grade_id):
    grade = get_object_or_404(
        CurriculumGrade.objects.select_related("framework"),
        pk=grade_id,
    )
    subjects = grade.subjects.annotate(
        indicator_count=Count("indicators", distinct=True),
        resource_count=Count(
            "resources",
            filter=Q(resources__is_approved=True, resources__is_free=True),
            distinct=True,
        ),
    )
    return JsonResponse(
        {
            "id": grade.pk,
            "code": grade.code,
            "name": grade.name,
            "level": grade.framework.level,
            "level_label": grade.framework.get_level_display(),
            "framework": grade.framework.name,
            "framework_version": grade.framework.version,
            "source_url": grade.source_url or grade.framework.official_url,
            "subjects": [
                {
                    "id": subject.pk,
                    "name": subject.name,
                    "catalogue_subject": subject.catalogue_subject or subject.name,
                    "source_url": subject.source_url or grade.source_url or grade.framework.official_url,
                    "indicator_count": subject.indicator_count,
                    "resource_count": subject.resource_count,
                }
                for subject in subjects
            ],
        }
    )


@require_GET
def curriculum_subject_detail(request, subject_id):
    subject = get_object_or_404(
        CurriculumSubject.objects.select_related("grade__framework"),
        pk=subject_id,
    )
    indicators = subject.indicators.prefetch_related(
        Prefetch(
            "resources",
            queryset=Resource.objects.filter(is_approved=True, is_free=True),
        )
    )
    return JsonResponse(
        {
            "id": subject.pk,
            "name": subject.name,
            "grade": subject.grade.name,
            "level": subject.grade.framework.level,
            "framework": subject.grade.framework.name,
            "source_url": subject.source_url or subject.grade.source_url or subject.grade.framework.official_url,
            "indicators": [
                {
                    "id": indicator.pk,
                    "strand": indicator.strand,
                    "sub_strand": indicator.sub_strand,
                    "standard_code": indicator.standard_code,
                    "indicator_code": indicator.indicator_code,
                    "statement": indicator.statement,
                    "source_url": indicator.source_url,
                    "resources": [
                        _resource_json(resource)
                        for resource in indicator.resources.all()
                    ],
                }
                for indicator in indicators
            ],
        }
    )


@require_GET
@api_authenticated
def account_api(request):
    user = request.user
    return JsonResponse(
        {
            "id": user.pk,
            "username": user.get_username(),
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "school": user.school.name if user.school_id else None,
            "enrollments": list(
                user.enrollments.values("course__slug", "status").order_by("course__slug")
            ),
        }
    )


@require_GET
@api_authenticated
def saved_resources(request):
    bookmarks = ResourceBookmark.objects.filter(
        user=request.user,
        resource__is_approved=True,
        resource__is_free=True,
    ).select_related("resource")
    return JsonResponse(
        {"results": [_resource_json(bookmark.resource) for bookmark in bookmarks]}
    )


@require_http_methods(["POST", "DELETE"])
@api_authenticated
def resource_bookmark(request, slug):
    resource = get_object_or_404(Resource, slug=slug, is_approved=True, is_free=True)
    if request.method == "DELETE":
        ResourceBookmark.objects.filter(user=request.user, resource=resource).delete()
        return JsonResponse({"saved": False})
    _, created = ResourceBookmark.objects.get_or_create(user=request.user, resource=resource)
    return JsonResponse({"saved": True, "created": created}, status=201 if created else 200)


@require_POST
@api_authenticated
def course_enroll(request, slug):
    course = get_object_or_404(
        Course.objects.annotate(lesson_count=Count("lessons", distinct=True)),
        slug=slug,
        is_published=True,
    )
    if course.price_ghs > 0:
        return JsonResponse(
            {"error": "payment_required", "message": "Online payment is not enabled yet."},
            status=402,
        )
    enrollment, created = Enrollment.objects.get_or_create(user=request.user, course=course)
    return JsonResponse(
        {
            "enrolled": True,
            "created": created,
            "status": enrollment.status,
            "course": _course_json(course),
        },
        status=201 if created else 200,
    )


def _public_quiz_json(quiz):
    return {
        "id": quiz.pk,
        "title": quiz.title,
        "questions": [
            {
                "id": question["id"],
                "question": question["question"],
                "choices": question["choices"],
            }
            for question in quiz.questions
        ],
    }


@require_POST
@api_authenticated
def course_quiz_generate(request, slug):
    with transaction.atomic():
        course = get_object_or_404(
            Course.objects.select_for_update(),
            slug=slug,
            is_published=True,
        )
        if not Enrollment.objects.filter(user=request.user, course=course).exists():
            return JsonResponse({"error": "course_enrollment_required"}, status=403)

        quiz = CourseQuiz.objects.filter(course=course).first()
        if quiz is None:
            lesson_texts = course.lessons.order_by("position", "id").values_list("content", flat=True)
            source_text = build_lesson_source(lesson_texts)
            if not source_text:
                return JsonResponse(
                    {"error": "lesson_text_required", "message": "Add lesson text before generating a practice test."},
                    status=400,
                )
            try:
                questions = generate_course_quiz(source_text)
            except QuizConfigurationError:
                logger.error("Gemini quiz generation is not configured.")
                return JsonResponse({"error": "quiz_generation_not_configured"}, status=503)
            except QuizGenerationError:
                logger.exception("Could not generate a course quiz.")
                return JsonResponse({"error": "quiz_generation_failed"}, status=502)
            quiz = CourseQuiz.objects.create(course=course, questions=questions)

    return JsonResponse(_public_quiz_json(quiz))


@require_POST
@api_authenticated
def course_quiz_submit(request, slug):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    if not Enrollment.objects.filter(user=request.user, course=course).exists():
        return JsonResponse({"error": "course_enrollment_required"}, status=403)
    quiz = get_object_or_404(CourseQuiz, course=course)
    try:
        payload = json.loads(request.body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"error": "invalid_json"}, status=400)
    if not isinstance(payload, dict) or not isinstance(payload.get("answers"), dict):
        return JsonResponse({"error": "answers_must_be_an_object"}, status=400)

    questions = quiz.questions
    valid_question_ids = {question["id"] for question in questions}
    answers = payload["answers"]
    if set(answers) != valid_question_ids or any(
        not isinstance(answer, str) or answer not in {"A", "B", "C", "D"}
        for answer in answers.values()
    ):
        return JsonResponse({"error": "provide_one_valid_answer_for_each_question"}, status=400)

    score = sum(
        answers[question["id"]] == question["correct_answer"]
        for question in questions
    )
    attempt = CourseQuizAttempt.objects.create(
        quiz=quiz,
        user=request.user,
        answers=answers,
        score=score,
        total=len(questions),
    )
    return JsonResponse(
        {
            "attempt_id": attempt.pk,
            "score": score,
            "total": len(questions),
            "questions": [
                {
                    "id": question["id"],
                    "correct_answer": question["correct_answer"],
                    "explanation": question["explanation"],
                }
                for question in questions
            ],
        }
    )


@require_POST
@api_authenticated
def lesson_complete(request, slug, lesson_id):
    course = get_object_or_404(Course, slug=slug, is_published=True)
    enrollment = get_object_or_404(
        Enrollment,
        user=request.user,
        course=course,
    )
    lesson = get_object_or_404(CourseLesson, pk=lesson_id, course=course)

    with transaction.atomic():
        LessonProgress.objects.get_or_create(user=request.user, lesson=lesson)
        total_lessons = course.lessons.count()
        completed_lessons = LessonProgress.objects.filter(
            user=request.user,
            lesson__course=course,
        ).count()
        if total_lessons and completed_lessons >= total_lessons:
            enrollment.status = Enrollment.Status.COMPLETED
            enrollment.completed_at = timezone.now()
            enrollment.save(update_fields=["status", "completed_at"])

    return JsonResponse(
        {
            "lesson_id": lesson.pk,
            "completed": True,
            "completed_lessons": completed_lessons,
            "total_lessons": total_lessons,
            "course_completed": enrollment.status == Enrollment.Status.COMPLETED,
        }
    )


@require_GET
@api_authenticated
def school_overview(request):
    user = request.user
    if user.role == User.Role.PLATFORM_ADMIN:
        school = None
    elif user.role == User.Role.SCHOOL_ADMIN and user.school_id and user.school.is_active:
        school = user.school
    else:
        return JsonResponse({"error": "school_administrator_access_required"}, status=403)

    users = User.objects.all() if school is None else User.objects.filter(school=school)
    enrollments = Enrollment.objects.all() if school is None else Enrollment.objects.filter(user__school=school)
    resources = Resource.objects.all() if school is None else Resource.objects.filter(school=school)
    courses = Course.objects.all() if school is None else Course.objects.filter(school=school)
    return JsonResponse(
        {
            "school": school.name if school else None,
            "schools": 1 if school else users.filter(role=User.Role.SCHOOL_ADMIN).count(),
            "learners": users.filter(role=User.Role.LEARNER).count(),
            "teachers": users.filter(role=User.Role.INSTRUCTOR).count(),
            "resources": resources.count(),
            "published_courses": courses.filter(is_published=True).count(),
            "enrollments": enrollments.count(),
            "completed_courses": enrollments.filter(status=Enrollment.Status.COMPLETED).count(),
        }
    )
