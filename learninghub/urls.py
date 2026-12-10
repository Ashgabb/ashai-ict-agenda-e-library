from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path
from django.views.generic import TemplateView

from portal import views


urlpatterns = [
    path("", views.home, name="home"),
    path("e-library/", views.e_library, name="e-library"),
    path("accounts/login/", auth_views.LoginView.as_view(
        template_name="accounts/login.html",
        redirect_authenticated_user=True,
    ), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/register/", views.register, name="register"),
    path("accounts/profile/", views.account_profile, name="account"),
    path("resources/<slug:slug>/read/", views.resource_pdf_read, name="resource-pdf-read"),
    path("courses/<slug:slug>/learn/", views.course_learning, name="course-learning"),
    path(
        "courses/<slug:slug>/materials/<int:material_id>/download/",
        views.course_material_download,
        name="course-material-download",
    ),
    path("courses/<slug:slug>/checkout/", views.course_checkout, name="course-checkout"),
    path("payments/paystack/callback/", views.paystack_callback, name="paystack-callback"),
    path("payments/paystack/webhook/", views.paystack_webhook, name="paystack-webhook"),
    path("admin/", admin.site.urls),
    path("api/v1/", include("portal.urls")),
]

if settings.DEBUG:
    urlpatterns += [
        path(
            "media/course_materials/<path:path>",
            views.deny_direct_course_media,
            name="deny-direct-course-material-media",
        )
    ]
    urlpatterns += staticfiles_urlpatterns()
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
