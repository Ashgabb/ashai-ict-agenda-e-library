# Community Learning Hub

A Django starter for the Community E-Library and E-Learning Platform. Its responsive homepage connects to paginated resource and course catalogues, learner accounts, bookmarks, and course enrolments. Administrators publish approved resources and courses through Django admin.

## Local development

Python 3.12 or newer is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The local development default is SQLite. Visit `http://127.0.0.1:8000/` for the Ashai ICT Agenda front page and `/e-library/` for the Community Learning Hub. Use `/accounts/register/` to create a learner account and `/admin/` to manage agenda projects, schools, resources, courses, and platform roles.

## Ashai ICT Agenda homepage

The public front page introduces Hon. Isaac Ashai Odamtten and presents the agenda's eight focus areas: school computer labs, school coding clubs, e-learning, digital skills training, a tech fair, ICT teacher workshops, a tech quiz, and competitions. The page links to the existing learning hub at `/e-library/`.

### Managing project details and images

Sign in to `/admin/` with an authorised staff account and open **Agenda projects**. Edit a project to update its title, summary, details, activities (one per line), display order, or visibility. Upload a real project photo or illustration in **Cover image** to replace the card's placeholder. Use the **Project images** inline section to upload, caption, describe, and order additional gallery images. The admin page previews the current images. To restore a built-in illustration, clear the uploaded image field and save; the placeholder will appear again. Uploaded images are stored under `media/agenda/projects/` with the configured storage backend.

To populate the local library with eight original sample textbooks for testing, run:

```powershell
python manage.py load_sample_books
```

The command is repeatable and only available when `DJANGO_DEBUG` is enabled. It marks its original demo resources as approved so they appear in the public catalogue; do not use sample content as production educational material.

To publish an e-book, sign in at `/admin/` with an authorised staff account, open **Resources**, and choose **Add resource**. Enter the title, a unique slug, description, subject, and select every applicable **Educational level** (for example, both JHS and SHS). Choose **Textbook** for the resource format, upload the cover in **Cover image**, and upload the PDF in **File**. Add the source and licence details; keep **Approved** off until the platform has confirmed it may distribute the material, then save and approve it. Approved free books display their uploaded cover in the public library; books without a cover use the generated fallback artwork. Learners can search the library and choose **Read** to open the PDF in the in-page reader; **Download for offline** remains available, and a new-tab link is provided if their browser cannot display PDFs inline.

## GES / NaCCA curriculum directory

After applying migrations, seed the KG, Primary, JHS, and SHS grade/subject directory:

```powershell
python manage.py load_ges_curriculum
```

The command is repeatable. KG, Primary, and JHS subjects are starter entries, not a complete grade-by-grade transcription; check the current NaCCA syllabus before treating them as authoritative. SHS subject indexes are loaded separately for Year 1, Year 2, and Year 3 from the Ministry curriculum microsite. Official learning standards are not copied into the database. Platform administrators can add sourced standards/indicators and map approved resources to curriculum subjects or indicators in Django admin.

Curriculum endpoints:

- `GET /api/v1/curriculum/` — frameworks and grades; optionally filter with `?level=kg|primary|jhs|shs`.
- `GET /api/v1/curriculum/grades/<id>/` — grade subjects and approved-resource counts.
- `GET /api/v1/curriculum/subjects/<id>/` — sourced learning indicators and their approved, free mapped resources.

Official references:

- [Ministry of Education curriculum microsite](https://curriculumresources.edu.gh/) and its [purpose and coverage](https://curriculumresources.edu.gh/purpose-of-microsite/).
- [SHS Year 1](https://curriculumresources.edu.gh/year1/), [Year 2](https://curriculumresources.edu.gh/year2/), and [Year 3](https://curriculumresources.edu.gh/year3/) subject indexes.
- [NaCCA](https://nacca.gov.gh/) and [Ghana Education Service](https://ges.gov.gh/).

## PostgreSQL and shared sessions

Set `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and `DATABASE_URL` in the deployment environment. Use a managed PostgreSQL database and keep credentials out of source control. The database URL is parsed with persistent, health-checked connections.

Paid-course checkout uses Paystack. Set `PAYSTACK_SECRET_KEY` in the server environment (start with a Paystack test key; never commit or paste the key into source). Configure the Paystack webhook URL as `https://<your-domain>/payments/paystack/webhook/`. Checkout redirects to Paystack-hosted payment; the app verifies the transaction server-to-server and only then creates the enrolment. Test signup, callback, and webhook flows with Paystack test mode before adding a live key.

For local PowerShell testing, set the test secret in the same terminal before starting Django:

```powershell
$env:PAYSTACK_SECRET_KEY = "sk_test_your_test_secret"
.\.venv\Scripts\python.exe manage.py runserver
```

Django sessions are stored in the database by default, so sessions are shared across application workers. For a Redis-backed session cache, set `REDIS_URL`; Django then uses its `cached_db` session backend, retaining the database as a persistence fallback. Configure TLS and private networking for production database and cache services.

Approved catalogue files are stored through Django's storage API, not as database blobs. Set `AWS_STORAGE_BUCKET_NAME` and `AWS_S3_REGION_NAME` to use private S3-compatible storage; otherwise files are stored locally for development. Keep production media in private object storage and serve access-controlled, time-limited URLs.

## Catalogue API

All list endpoints are paginated (`page`, `page_size`, maximum page size 100):

- `GET /api/v1/resources/` — approved, free resources; supports `search`, `subject`, `level`, and `type`.
- `GET /api/v1/resources/<slug>/` — approved resource details.
- `GET /resources/<slug>/read/` — streams an approved PDF inline for the browser reader.
- `GET /api/v1/courses/` — published courses; supports `search`, `subject`, and `level`.
- `GET /api/v1/courses/<slug>/` — public course details, price, instructor, and lesson outline (without lesson content).
- `POST /api/v1/courses/<slug>/enroll/` — enrol the signed-in user in a free course.
- `GET /courses/<slug>/learn/` — enrolled-only lesson and course-material page.
- `GET /courses/<slug>/materials/<id>/download/` — protected file download; explicitly marked preview files are public.
- `POST /api/v1/courses/<slug>/quiz/` and `POST /api/v1/courses/<slug>/quiz/submit/` — enrolled-only test generation and scoring.
- `GET`/`POST /courses/<slug>/checkout/` — signed-in learner checkout for a published paid course.
- `GET /payments/paystack/callback/` — verifies the hosted-checkout return with Paystack.
- `POST /payments/paystack/webhook/` — validates Paystack’s signed `charge.success` event.
- `POST /api/v1/courses/<slug>/lessons/<lesson-id>/complete/` — record lesson progress for an enrolled learner.
- `GET /api/v1/library/saved/` and `POST`/`DELETE /api/v1/resources/<slug>/bookmark/` — signed-in learner library.
- `GET /api/v1/me/` — current signed-in account.
- `GET /api/v1/school/overview/` — school-scoped metrics for school administrators, or platform-wide counts for platform administrators.

API writes use Django's CSRF protection and require a login session. Public registration always creates a learner; elevated roles and school assignments must be granted by an authorised administrator. Django's admin site is restricted to staff accounts.

The course details dialog lets learners review the outline and fee before enrolling or closing it. Paid-course enrolment requires a configured Paystack secret key and webhook URL; payment secrets must stay in the deployment environment.

## Course lessons, resources, and practice tests

In Django admin, add course lessons and attach course materials as uploaded files, web links, or video links. Materials marked as previews appear in public course details; the remaining lessons and materials require enrolment. Uploaded lesson files are served through an access-checked download route rather than exposing their storage URLs.

Enrolled learners can open a course's learning page, review lesson content and resources, mark lessons complete, and generate a five-question multiple-choice practice test. Quiz questions are generated once per course from lesson text only; uploaded files, external links, videos, and learner details are not sent to the AI provider. Lesson text is limited to 12,000 characters for generation. Correct answers stay server-side until submission, and scores are calculated and saved by the application.

To enable test generation, set `GEMINI_API_KEY` in the server environment and use a paid Google Gemini API tier if you do not want prompts used to improve Google's products. The default model is `gemini-3.5-flash-lite`; override it with `GEMINI_MODEL` if needed. No key is required to run the rest of the platform, but quiz generation returns a clear unavailable response until configured. Do not put personal or sensitive information in lesson text.

## Scaling notes

Resource and course records stay in PostgreSQL; uploaded files stay in the configured storage backend. The catalogue has filter indexes, unique constraints for enrolments/bookmarks/progress, bounded pagination, and PostgreSQL full-text search. Redis is optional for shared caching; sessions remain persistent in PostgreSQL. For large catalogues or high concurrency, monitor query plans, connection counts, storage delivery, and cache hit rates before scaling application workers.
