from io import BytesIO, StringIO
import hashlib
import hmac
import json
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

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
    CurriculumIndicator,
    CurriculumSubject,
    Enrollment,
    LessonProgress,
    Resource,
    ResourceLevel,
    School,
    User,
)


def make_resource(**fields):
    levels = fields.pop("educational_levels", [Resource.Level.ALL])
    resource = Resource.objects.create(**fields)
    resource.educational_levels.set(ResourceLevel.objects.filter(code__in=levels))
    return resource


class PortalPageTests(TestCase):
    def test_homepage_renders_the_ashai_agenda_and_link_to_the_e_library(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ashai ICT Agenda")
        self.assertContains(response, 'name="theme-color" content="#11863e"')
        self.assertContains(response, "Empowering the youth through")
        self.assertContains(response, "Technology and Soft skills")
        self.assertNotContains(response, "Promoting digital literacy for socio-economic development.")
        self.assertContains(response, "Hon. Isaac Ashai Odamtten")
        self.assertContains(response, "ashai/ashai-ict-agenda-logo.png")
        self.assertContains(response, "Manhean Coding Club")
        self.assertContains(response, "ashai/manhean-coding-club-logo.jpg")
        self.assertContains(response, 'aria-label="Filter agenda topics"')
        self.assertContains(response, 'data-agenda-filter="events"')
        self.assertContains(response, 'id="tech-quiz"')
        self.assertContains(response, "Five quick questions")
        self.assertContains(response, "Question 1 of 5")
        self.assertContains(response, "Take the")
        self.assertContains(response, "Tech Challenge!")
        self.assertContains(response, reverse("e-library"))
        for component in (
            "Computer Labs for Schools",
            "Coding Clubs at Schools",
            "E-Learning",
            "Digital Skills Training",
            "Tech Fair",
            "ICT Teachers Workshop",
            "Tech Quiz",
            "Competitions",
        ):
            self.assertContains(response, component)

    def test_e_library_remains_available_and_links_back_to_the_agenda(self):
        response = self.client.get(reverse("e-library"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Community Learning Hub")
        self.assertContains(response, "/static/learninghub/styles.css")
        self.assertContains(response, "Manhean Coding Club")
        self.assertContains(response, "ashai/manhean-coding-club-logo.jpg")

    def test_agenda_project_cards_open_accessible_details_with_image_galleries(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'role="button" tabindex="0" aria-haspopup="dialog"')
        self.assertContains(response, 'id="project-dialog" aria-labelledby="project-dialog-title"')
        self.assertContains(response, "Activities shown are examples")
        self.assertEqual(response.content.count(b'class="project-gallery-grid"'), 8)
        self.assertContains(response, 'name="theme-color" content="#11863e"')
        self.assertContains(response, 'href="/"')
        project_data = response.context["agenda_projects_json"]["projects"]
        self.assertEqual(len(project_data), 8)
        self.assertTrue(all(len(project["gallery"]) == 3 for project in project_data))

    def test_homepage_uses_admin_managed_project_images_and_details(self):
        project = AgendaProject.objects.get(slug="computer-labs-for-schools")
        project.summary = "Updated project summary from admin."
        project.cover_image.name = "agenda/projects/covers/admin-cover.jpg"
        project.save()
        gallery_image = project.gallery_images.first()
        gallery_image.image.name = "agenda/projects/gallery/admin-photo.jpg"
        gallery_image.save()

        response = self.client.get(reverse("home"))
        projects = response.context["agenda_projects_json"]["projects"]
        project_data = next(item for item in projects if item["slug"] == project.slug)

        self.assertEqual(project_data["summary"], "Updated project summary from admin.")
        self.assertEqual(
            project_data["cover_url"],
            "/media/agenda/projects/covers/admin-cover.jpg",
        )
        self.assertEqual(
            project_data["gallery"][0]["url"],
            "/media/agenda/projects/gallery/admin-photo.jpg",
        )

    def test_agenda_project_admin_exposes_cover_upload_and_gallery_editor(self):
        project = AgendaProject.objects.get(slug="computer-labs-for-schools")
        User.objects.create_superuser(
            username="agenda-admin",
            email="agenda-admin@example.test",
            password="AgendaAdmin!2468",
        )
        self.client.login(username="agenda-admin", password="AgendaAdmin!2468")

        response = self.client.get(
            reverse("admin:portal_agendaproject_change", args=[project.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="cover_image"')
        self.assertContains(response, 'name="gallery_images-0-image"')
        self.assertContains(response, "Current cover")
        self.assertContains(response, "Current image")


class RegistrationTests(TestCase):
    def test_public_registration_creates_only_a_learner_account(self):
        next_url = "/courses/digital-basics/checkout/"
        response = self.client.post(
            reverse("register"),
            {
                "username": "new-learner",
                "email": "learner@example.test",
                "first_name": "New",
                "last_name": "Learner",
                "password1": "GhanaLearn!5842",
                "password2": "GhanaLearn!5842",
                "next": next_url,
            },
        )

        user = User.objects.get(username="new-learner")
        self.assertRedirects(response, next_url, fetch_redirect_response=False)
        self.assertEqual(user.role, User.Role.LEARNER)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_registration_rejects_external_next_urls(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "safe-learner",
                "email": "safe@example.test",
                "first_name": "Safe",
                "last_name": "Learner",
                "password1": "GhanaLearn!5842",
                "password2": "GhanaLearn!5842",
                "next": "https://example.invalid/",
            },
        )

        self.assertRedirects(response, reverse("home"), fetch_redirect_response=False)


class ResourceCatalogTests(TestCase):
    def setUp(self):
        make_resource(
            title="JHS Algebra Starter",
            slug="jhs-algebra",
            description="A practice guide to equations and algebra.",
            subject="Mathematics",
            educational_levels=[Resource.Level.JHS],
            resource_format=Resource.Format.STUDY_GUIDE,
            is_approved=True,
        )
        make_resource(
            title="General Mathematics Reference",
            slug="general-mathematics",
            description="An open resource for every learner.",
            subject="Mathematics",
            educational_levels=[Resource.Level.ALL],
            resource_format=Resource.Format.TEXTBOOK,
            is_approved=True,
        )
        make_resource(
            title="Unreviewed Algebra Notes",
            slug="unreviewed-algebra",
            description="Not visible until approved.",
            subject="Mathematics",
            educational_levels=[Resource.Level.JHS],
            resource_format=Resource.Format.STUDY_GUIDE,
            is_approved=False,
        )

    def test_catalog_search_filters_and_excludes_unapproved_resources(self):
        response = self.client.get(
            reverse("api-resource-list"),
            {"search": "algebra", "level": Resource.Level.JHS},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(response.json()["results"][0]["slug"], "jhs-algebra")

    def test_catalog_supports_pagination_and_rejects_malformed_page_size(self):
        response = self.client.get(reverse("api-resource-list"), {"page_size": "1"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 2)
        self.assertEqual(len(response.json()["results"]), 1)

        invalid_response = self.client.get(reverse("api-resource-list"), {"page_size": "large"})
        self.assertEqual(invalid_response.status_code, 400)

    def test_invalid_level_filter_returns_a_clear_client_error(self):
        response = self.client.get(reverse("api-resource-list"), {"level": "university"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "invalid_educational_level")

    def test_book_can_have_multiple_levels_and_an_uploaded_cover(self):
        resource = make_resource(
            title="Across Levels Science Book",
            slug="across-levels-science",
            description="A science book suitable for more than one level.",
            subject="Science",
            educational_levels=[Resource.Level.JHS, Resource.Level.SHS],
            resource_format=Resource.Format.TEXTBOOK,
            cover_image="resources/covers/across-levels.png",
            is_approved=True,
        )

        detail = self.client.get(
            reverse("api-resource-detail", kwargs={"slug": resource.slug})
        ).json()

        self.assertEqual(
            detail["educational_levels"],
            [Resource.Level.JHS, Resource.Level.SHS],
        )
        self.assertEqual(detail["level_label"], "JHS · SHS")
        self.assertEqual(
            detail["cover_image_url"],
            "/media/resources/covers/across-levels.png",
        )
        for level in (Resource.Level.JHS, Resource.Level.SHS):
            response = self.client.get(
                reverse("api-resource-list"),
                {"search": "Across Levels Science", "level": level},
            )
            self.assertEqual(response.json()["count"], 1)
            self.assertEqual(response.json()["results"][0]["slug"], resource.slug)

    def test_pdf_resource_detail_identifies_the_browser_readable_file(self):
        resource = make_resource(
            title="PDF Reading Sample",
            slug="pdf-reading-sample",
            description="A sample e-book file.",
            subject="Science",
            educational_levels=[Resource.Level.JHS],
            resource_format=Resource.Format.TEXTBOOK,
            file="resources/ebooks/science-sample.pdf",
            is_approved=True,
        )

        response = self.client.get(
            reverse("api-resource-detail", kwargs={"slug": resource.slug})
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_pdf"])
        self.assertTrue(response.json()["download_url"].endswith(".pdf"))
        read_url = response.json()["read_url"]
        self.assertEqual(
            read_url,
            reverse("resource-pdf-read", kwargs={"slug": resource.slug}),
        )

        with patch("django.core.files.storage.FileSystemStorage.open", return_value=BytesIO(b"pdf")):
            read_response = self.client.get(read_url)
        self.assertEqual(read_response.status_code, 200)
        self.assertEqual(read_response["Content-Type"], "application/pdf")
        self.assertEqual(read_response["X-Frame-Options"], "SAMEORIGIN")
        self.assertTrue(read_response["Content-Disposition"].startswith("inline"))

    def test_bookmarks_require_login_and_are_idempotent(self):
        url = reverse("api-resource-bookmark", kwargs={"slug": "jhs-algebra"})
        self.assertEqual(self.client.post(url).status_code, 401)

        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)
        self.assertEqual(self.client.post(url).status_code, 201)
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(learner.resource_bookmarks.count(), 1)
        self.assertEqual(self.client.delete(url).status_code, 200)
        self.assertEqual(learner.resource_bookmarks.count(), 0)


@override_settings(DEBUG=True)
class SampleBookCommandTests(TestCase):
    def test_command_is_repeatable_and_creates_visible_sample_textbooks(self):
        call_command("load_sample_books", stdout=StringIO())
        call_command("load_sample_books", stdout=StringIO())

        self.assertEqual(
            Resource.objects.filter(slug__startswith="sample-").count(),
            8,
        )
        response = self.client.get(reverse("api-resource-list"), {"type": Resource.Format.TEXTBOOK})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 8)
        self.assertTrue(all(item["slug"].startswith("sample-") for item in response.json()["results"]))


class CurriculumDirectoryTests(TestCase):
    def setUp(self):
        framework = CurriculumFramework.objects.create(
            level=CurriculumFramework.Level.PRIMARY,
            name="NaCCA Primary Curriculum",
            official_url="https://nacca.gov.gh/",
            position=2,
        )
        self.grade = CurriculumGrade.objects.create(
            framework=framework,
            code="P1",
            name="Primary 1",
            source_url="https://curriculumresources.edu.gh/",
            position=1,
        )
        self.subject = CurriculumSubject.objects.create(
            grade=self.grade,
            name="Mathematics",
            source_url="https://nacca.gov.gh/",
        )
        self.resource = make_resource(
            title="Primary Mathematics Sample",
            slug="primary-mathematics-sample",
            description="A reviewed sample resource.",
            subject="Mathematics",
            educational_levels=[Resource.Level.PRIMARY],
            resource_format=Resource.Format.TEXTBOOK,
            is_approved=True,
        )
        self.subject.resources.add(self.resource)
        indicator = CurriculumIndicator.objects.create(
            subject=self.subject,
            strand="Number",
            indicator_code="P1.1",
            statement="Recognise and describe number patterns.",
            source_url="https://nacca.gov.gh/",
        )
        indicator.resources.add(self.resource)

    def test_curriculum_directory_lists_official_grade_and_subject_sources(self):
        framework_response = self.client.get(reverse("api-curriculum-list"), {"level": "primary"})

        self.assertEqual(framework_response.status_code, 200)
        framework = framework_response.json()["frameworks"][0]
        self.assertEqual(framework["name"], "NaCCA Primary Curriculum")
        self.assertEqual(framework["grades"][0]["code"], "P1")
        self.assertEqual(framework["grades"][0]["subject_count"], 1)

        grade_response = self.client.get(
            reverse("api-curriculum-grade", kwargs={"grade_id": self.grade.pk})
        )
        subject = grade_response.json()["subjects"][0]
        self.assertEqual(subject["name"], "Mathematics")
        self.assertEqual(subject["indicator_count"], 1)
        self.assertEqual(subject["resource_count"], 1)

    def test_indicator_detail_only_includes_approved_resources(self):
        unapproved = make_resource(
            title="Unreviewed Curriculum Material",
            slug="unreviewed-curriculum-material",
            description="Awaiting review.",
            subject="Mathematics",
            educational_levels=[Resource.Level.PRIMARY],
            resource_format=Resource.Format.TEXTBOOK,
            is_approved=False,
        )
        indicator = self.subject.indicators.get()
        indicator.resources.add(unapproved)

        response = self.client.get(
            reverse("api-curriculum-subject", kwargs={"subject_id": self.subject.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["indicators"][0]["statement"], "Recognise and describe number patterns.")
        self.assertEqual(
            [resource["slug"] for resource in response.json()["indicators"][0]["resources"]],
            [self.resource.slug],
        )

    def test_invalid_curriculum_level_returns_a_clear_client_error(self):
        response = self.client.get(reverse("api-curriculum-list"), {"level": "university"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "invalid_curriculum_level")


class LoadGesCurriculumCommandTests(TestCase):
    def test_seed_command_is_repeatable_and_keeps_shs_subjects_year_specific(self):
        call_command("load_ges_curriculum", stdout=StringIO())
        initial_subject_count = CurriculumSubject.objects.count()

        call_command("load_ges_curriculum", stdout=StringIO())

        self.assertEqual(CurriculumGrade.objects.count(), 14)
        self.assertEqual(CurriculumSubject.objects.count(), initial_subject_count)
        self.assertEqual(
            CurriculumFramework.objects.get(level=CurriculumFramework.Level.KG).grades.count(),
            2,
        )
        shs_year_2 = CurriculumGrade.objects.get(code="SHS2")
        subject_names = set(shs_year_2.subjects.values_list("name", flat=True))
        self.assertIn("Automotive and Metal Technology", subject_names)
        self.assertNotIn("Intervention English", subject_names)


class CourseEnrollmentTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            title="Digital Basics",
            slug="digital-basics",
            description="An introductory digital skills course.",
            subject="Computing",
            level=Course.Level.BEGINNER,
            is_published=True,
        )

    def test_enrollment_requires_a_session_and_is_idempotent(self):
        url = reverse("api-course-enroll", kwargs={"slug": self.course.slug})
        self.assertEqual(self.client.post(url).status_code, 401)

        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)
        self.assertEqual(self.client.post(url).status_code, 201)
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(Enrollment.objects.filter(user=learner, course=self.course).count(), 1)

    def test_public_course_detail_shows_price_and_lesson_curriculum(self):
        lesson = CourseLesson.objects.create(
            course=self.course,
            title="Getting started",
            summary="Learn the core concepts.",
            content="Lesson materials are only available after enrolment.",
            position=1,
            duration_minutes=25,
            is_preview=True,
        )

        response = self.client.get(
            reverse("api-course-detail", kwargs={"slug": self.course.slug})
        )

        self.assertEqual(response.status_code, 200)
        details = response.json()
        self.assertEqual(details["description"], self.course.description)
        self.assertEqual(details["price_ghs"], "0.00")
        self.assertEqual(details["lesson_count"], 1)
        self.assertEqual(details["lessons"][0]["id"], lesson.pk)
        self.assertEqual(details["lessons"][0]["summary"], "Learn the core concepts.")
        self.assertTrue(details["lessons"][0]["is_preview"])
        self.assertNotIn("content", details["lessons"][0])

    def test_unpublished_course_detail_is_not_public(self):
        self.course.is_published = False
        self.course.save(update_fields=["is_published"])

        response = self.client.get(
            reverse("api-course-detail", kwargs={"slug": self.course.slug})
        )

        self.assertEqual(response.status_code, 404)

    def test_paid_course_enrollment_waits_for_payments_to_be_enabled(self):
        self.course.price_ghs = "100.00"
        self.course.save(update_fields=["price_ghs"])
        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)

        response = self.client.post(reverse("api-course-enroll", kwargs={"slug": self.course.slug}))

        self.assertEqual(response.status_code, 402)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_paid_checkout_redirects_signed_out_users_to_signup_with_return_path(self):
        self.course.price_ghs = "100.00"
        self.course.save(update_fields=["price_ghs"])
        checkout_url = reverse("course-checkout", kwargs={"slug": self.course.slug})

        response = self.client.get(checkout_url)

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("register")))
        self.assertIn("next=", response.url)

    @override_settings(PAYSTACK_SECRET_KEY="")
    def test_checkout_explains_when_paystack_is_not_configured(self):
        self.course.price_ghs = "100.00"
        self.course.save(update_fields=["price_ghs"])
        learner = User.objects.create_user(
            username="payer",
            password="Learning!2468",
            email="payer@example.test",
        )
        self.client.force_login(learner)

        response = self.client.post(
            reverse("course-checkout", kwargs={"slug": self.course.slug})
        )

        self.assertEqual(response.status_code, 503)
        self.assertContains(response, "Secure checkout is not configured yet.", status_code=503)
        self.assertEqual(CoursePayment.objects.count(), 0)

    @override_settings(PAYSTACK_SECRET_KEY="sk_test_example")
    def test_checkout_sends_the_server_price_to_paystack_and_redirects(self):
        self.course.price_ghs = "125.50"
        self.course.save(update_fields=["price_ghs"])
        learner = User.objects.create_user(
            username="payer",
            password="Learning!2468",
        )
        self.client.force_login(learner)

        def initialize_transaction(path, method, payload):
            return {
                "reference": payload["reference"],
                "authorization_url": "https://checkout.paystack.com/checkout-id",
            }

        with patch("portal.views.paystack_request", side_effect=initialize_transaction) as request:
            response = self.client.post(
                reverse("course-checkout", kwargs={"slug": self.course.slug}),
                {"email": "payer@example.test"},
            )

        learner.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "https://checkout.paystack.com/checkout-id")
        self.assertEqual(CoursePayment.objects.get().amount_kobo, 12550)
        payload = request.call_args.kwargs["payload"]
        self.assertEqual(payload["amount"], 12550)
        self.assertEqual(payload["currency"], "GHS")
        self.assertEqual(payload["email"], learner.email)
        self.assertEqual(learner.email, "payer@example.test")
        self.assertIn("/payments/paystack/callback/", payload["callback_url"])

    @override_settings(PAYSTACK_SECRET_KEY="sk_test_example")
    def test_verified_paystack_callback_creates_enrollment_once(self):
        self.course.price_ghs = "100.00"
        self.course.save(update_fields=["price_ghs"])
        payment = CoursePayment.objects.create(
            user=User.objects.create_user(username="payer", password="Learning!2468"),
            course=self.course,
            reference="paystack-reference-123",
            amount_kobo=10000,
        )
        verified_transaction = {
            "reference": payment.reference,
            "status": "success",
            "amount": 10000,
            "currency": "GHS",
        }

        with patch("portal.views.paystack_request", return_value=verified_transaction) as verify:
            response = self.client.get(
                reverse("paystack-callback"),
                {"reference": payment.reference},
            )
            repeated_response = self.client.get(
                reverse("paystack-callback"),
                {"reference": payment.reference},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Payment confirmed")
        self.assertEqual(repeated_response.status_code, 200)
        self.assertEqual(verify.call_count, 1)
        self.assertEqual(CoursePayment.objects.get(pk=payment.pk).status, CoursePayment.Status.SUCCESSFUL)
        self.assertEqual(Enrollment.objects.filter(user=payment.user, course=self.course).count(), 1)

    @override_settings(PAYSTACK_SECRET_KEY="sk_test_example")
    def test_success_response_with_wrong_amount_does_not_enrol_learner(self):
        self.course.price_ghs = "100.00"
        self.course.save(update_fields=["price_ghs"])
        payment = CoursePayment.objects.create(
            user=User.objects.create_user(username="payer", password="Learning!2468"),
            course=self.course,
            reference="paystack-reference-mismatch",
            amount_kobo=10000,
        )
        with patch(
            "portal.views.paystack_request",
            return_value={
                "reference": payment.reference,
                "status": "success",
                "amount": 9000,
                "currency": "GHS",
            },
        ):
            response = self.client.get(
                reverse("paystack-callback"),
                {"reference": payment.reference},
            )

        self.assertContains(response, "We could not confirm this payment.")
        self.assertEqual(Enrollment.objects.count(), 0)
        self.assertEqual(CoursePayment.objects.get(pk=payment.pk).status, CoursePayment.Status.PENDING)

    @override_settings(PAYSTACK_SECRET_KEY="sk_test_example")
    def test_signed_paystack_webhook_enrols_learner(self):
        self.course.price_ghs = "100.00"
        self.course.save(update_fields=["price_ghs"])
        payment = CoursePayment.objects.create(
            user=User.objects.create_user(username="payer", password="Learning!2468"),
            course=self.course,
            reference="paystack-webhook-reference",
            amount_kobo=10000,
        )
        transaction_data = {
            "reference": payment.reference,
            "status": "success",
            "amount": 10000,
            "currency": "GHS",
        }
        payload = json.dumps({"event": "charge.success", "data": transaction_data}).encode("utf-8")
        signature = hmac.new(b"sk_test_example", payload, hashlib.sha512).hexdigest()

        response = self.client.post(
            reverse("paystack-webhook"),
            data=payload,
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE=signature,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(CoursePayment.objects.get(pk=payment.pk).status, CoursePayment.Status.SUCCESSFUL)
        self.assertEqual(Enrollment.objects.filter(user=payment.user, course=self.course).count(), 1)

    @override_settings(PAYSTACK_SECRET_KEY="sk_test_example")
    def test_paystack_webhook_rejects_an_invalid_signature(self):
        response = self.client.post(
            reverse("paystack-webhook"),
            data=b'{"event":"charge.success","data":{}}',
            content_type="application/json",
            HTTP_X_PAYSTACK_SIGNATURE="invalid",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Enrollment.objects.count(), 0)

    def test_lesson_completion_requires_enrollment_and_is_repeatable(self):
        lesson = CourseLesson.objects.create(
            course=self.course,
            title="Getting started",
            position=1,
        )
        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)
        url = reverse(
            "api-lesson-complete",
            kwargs={"slug": self.course.slug, "lesson_id": lesson.pk},
        )
        self.assertEqual(self.client.post(url).status_code, 404)

        Enrollment.objects.create(user=learner, course=self.course)
        first_response = self.client.post(url)
        second_response = self.client.post(url)

        self.assertEqual(first_response.status_code, 200)
        self.assertTrue(first_response.json()["course_completed"])
        self.assertEqual(second_response.status_code, 200)
        self.assertEqual(LessonProgress.objects.filter(user=learner, lesson=lesson).count(), 1)
        self.assertEqual(
            Enrollment.objects.get(user=learner, course=self.course).status,
            Enrollment.Status.COMPLETED,
        )


class CourseMaterialsQuizTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(
            title="Digital Basics",
            slug="digital-basics",
            description="An introductory digital skills course.",
            subject="Computing",
            is_published=True,
        )

    def make_questions(self):
        return [
            {
                "id": f"q{index}",
                "question": f"Question {index}?",
                "choices": {
                    "A": "First answer",
                    "B": "Second answer",
                    "C": "Third answer",
                    "D": "Fourth answer",
                },
                "correct_answer": "A" if index == 1 else "B",
                "explanation": f"Explanation {index}.",
            }
            for index in range(1, 6)
        ]

    def test_public_course_details_only_return_preview_materials(self):
        lesson = CourseLesson.objects.create(
            course=self.course,
            title="Online safety",
            position=1,
        )
        CourseMaterial.objects.create(
            course=self.course,
            title="Course preview link",
            material_type=CourseMaterial.Type.LINK,
            url="https://example.test/preview",
            is_preview=True,
        )
        CourseMaterial.objects.create(
            course=self.course,
            lesson=lesson,
            title="Private lesson video",
            material_type=CourseMaterial.Type.VIDEO,
            url="https://example.test/private",
        )

        response = self.client.get(reverse("api-course-detail", kwargs={"slug": self.course.slug}))

        self.assertEqual(response.status_code, 200)
        details = response.json()
        self.assertEqual([item["title"] for item in details["materials"]], ["Course preview link"])
        self.assertEqual(details["lessons"][0]["materials"], [])
        self.assertNotContains(response, "private")

    def test_course_learning_and_downloads_require_enrollment_unless_preview(self):
        lesson = CourseLesson.objects.create(
            course=self.course,
            title="Online safety",
            content="Keep account passwords private.",
            position=1,
        )
        private_file = CourseMaterial.objects.create(
            course=self.course,
            lesson=lesson,
            title="Lesson handout",
            material_type=CourseMaterial.Type.FILE,
            file="course_materials/handout.pdf",
        )
        learning_url = reverse("course-learning", kwargs={"slug": self.course.slug})
        download_url = reverse(
            "course-material-download",
            kwargs={"slug": self.course.slug, "material_id": private_file.pk},
        )

        self.assertEqual(self.client.get(learning_url).status_code, 302)
        self.assertEqual(self.client.get(download_url).status_code, 403)

        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)
        self.assertEqual(self.client.get(learning_url).status_code, 403)
        self.assertEqual(self.client.get(download_url).status_code, 403)

        Enrollment.objects.create(user=learner, course=self.course)
        learning_response = self.client.get(learning_url)
        self.assertEqual(learning_response.status_code, 200)
        self.assertContains(learning_response, "Keep account passwords private.")

        with patch("django.core.files.storage.FileSystemStorage.open", return_value=BytesIO(b"pdf")):
            download_response = self.client.get(download_url)
        self.assertEqual(download_response.status_code, 200)
        self.assertIn("attachment", download_response["Content-Disposition"])

    def test_quiz_is_cached_and_correct_answers_are_returned_only_after_submission(self):
        learner = User.objects.create_user(username="learner", password="Learning!2468")
        quiz_url = reverse("api-course-quiz", kwargs={"slug": self.course.slug})
        submit_url = reverse("api-course-quiz-submit", kwargs={"slug": self.course.slug})

        self.assertEqual(self.client.post(quiz_url).status_code, 401)
        self.client.force_login(learner)
        self.assertEqual(self.client.post(quiz_url).status_code, 403)
        Enrollment.objects.create(user=learner, course=self.course)
        CourseLesson.objects.create(
            course=self.course,
            title="Online safety",
            content="Use strong passwords and protect account access.",
            position=1,
        )
        CourseMaterial.objects.create(
            course=self.course,
            title="Private video",
            material_type=CourseMaterial.Type.VIDEO,
            url="https://example.test/private-video",
        )

        with patch("portal.views.generate_course_quiz", return_value=self.make_questions()) as generate:
            generated_response = self.client.post(quiz_url)
            cached_response = self.client.post(quiz_url)

        self.assertEqual(generated_response.status_code, 200)
        self.assertEqual(cached_response.status_code, 200)
        self.assertEqual(generate.call_count, 1)
        self.assertIn("strong passwords", generate.call_args.args[0])
        self.assertNotIn("private-video", generate.call_args.args[0])
        self.assertNotIn("correct_answer", generated_response.json()["questions"][0])

        answers = {f"q{index}": "A" for index in range(1, 6)}
        submission = self.client.post(
            submit_url,
            data=json.dumps({"answers": answers}),
            content_type="application/json",
        )
        self.assertEqual(submission.status_code, 200)
        self.assertEqual(submission.json()["score"], 1)
        self.assertEqual(len(submission.json()["questions"]), 5)
        self.assertEqual(CourseQuizAttempt.objects.count(), 1)

    def test_quiz_requires_lesson_text_and_rejects_incomplete_answers(self):
        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)
        Enrollment.objects.create(user=learner, course=self.course)
        quiz_url = reverse("api-course-quiz", kwargs={"slug": self.course.slug})

        with patch("portal.views.generate_course_quiz") as generate:
            response = self.client.post(quiz_url)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "lesson_text_required")
        generate.assert_not_called()

        quiz = CourseQuiz.objects.create(course=self.course, questions=self.make_questions())
        submission = self.client.post(
            reverse("api-course-quiz-submit", kwargs={"slug": self.course.slug}),
            data=json.dumps({"answers": {"q1": "A"}}),
            content_type="application/json",
        )
        self.assertEqual(submission.status_code, 400)
        self.assertEqual(CourseQuizAttempt.objects.filter(quiz=quiz).count(), 0)

    @override_settings(GEMINI_API_KEY="")
    def test_quiz_generation_reports_missing_provider_configuration(self):
        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)
        Enrollment.objects.create(user=learner, course=self.course)
        CourseLesson.objects.create(
            course=self.course,
            title="Online safety",
            content="Use strong passwords and protect account access.",
        )

        response = self.client.post(
            reverse("api-course-quiz", kwargs={"slug": self.course.slug})
        )

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"], "quiz_generation_not_configured")


class SchoolAccessTests(TestCase):
    def test_school_metrics_are_limited_to_school_administrators(self):
        school = School.objects.create(name="Community School", slug="community-school")
        learner = User.objects.create_user(username="learner", password="Learning!2468")
        self.client.force_login(learner)
        url = reverse("api-school-overview")
        self.assertEqual(self.client.get(url).status_code, 403)

        school_admin = User.objects.create_user(
            username="school-admin",
            password="Learning!2468",
            role=User.Role.SCHOOL_ADMIN,
            school=school,
        )
        self.client.force_login(school_admin)
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["school"], school.name)
