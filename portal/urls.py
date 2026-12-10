from django.urls import path

from . import views


urlpatterns = [
    path("resources/", views.resource_list, name="api-resource-list"),
    path("resources/<slug:slug>/", views.resource_detail, name="api-resource-detail"),
    path("resources/<slug:slug>/bookmark/", views.resource_bookmark, name="api-resource-bookmark"),
    path("library/saved/", views.saved_resources, name="api-saved-resources"),
    path("courses/", views.course_list, name="api-course-list"),
    path("courses/<slug:slug>/", views.course_detail, name="api-course-detail"),
    path("courses/<slug:slug>/enroll/", views.course_enroll, name="api-course-enroll"),
    path("courses/<slug:slug>/quiz/", views.course_quiz_generate, name="api-course-quiz"),
    path(
        "courses/<slug:slug>/quiz/submit/",
        views.course_quiz_submit,
        name="api-course-quiz-submit",
    ),
    path("curriculum/", views.curriculum_list, name="api-curriculum-list"),
    path("curriculum/grades/<int:grade_id>/", views.curriculum_grade_detail, name="api-curriculum-grade"),
    path(
        "curriculum/subjects/<int:subject_id>/",
        views.curriculum_subject_detail,
        name="api-curriculum-subject",
    ),
    path(
        "courses/<slug:slug>/lessons/<int:lesson_id>/complete/",
        views.lesson_complete,
        name="api-lesson-complete",
    ),
    path("school/overview/", views.school_overview, name="api-school-overview"),
    path("me/", views.account_api, name="api-account"),
]
