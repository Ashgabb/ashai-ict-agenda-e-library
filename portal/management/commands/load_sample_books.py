from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from portal.models import Resource, ResourceLevel


SAMPLE_BOOKS = [
    {
        "title": "Sample Mathematics Textbook: Number and Algebra",
        "slug": "sample-mathematics-number-algebra",
        "subject": "Mathematics",
        "educational_levels": [Resource.Level.JHS, Resource.Level.SHS],
        "description": "Original sample chapters on fractions, ratios, number patterns, and introductory algebra.",
        "content": (
            "Fractions represent equal parts of a whole. To add fractions with different "
            "denominators, first rewrite them with a common denominator. For example, "
            "1/3 + 1/6 = 2/6 + 1/6 = 1/2.\n\n"
            "A ratio compares quantities. If a mixture uses 2 cups of flour for every "
            "3 cups of water, the flour-to-water ratio is 2:3. Multiplying both parts "
            "by the same number keeps the ratio equivalent.\n\n"
            "In algebra, a letter can stand for an unknown number. If x + 7 = 12, "
            "subtract 7 from both sides to find x = 5. Check by substituting 5 for x."
        ),
    },
    {
        "title": "Sample Integrated Science Textbook: Living Things",
        "slug": "sample-integrated-science-living-things",
        "subject": "Science",
        "educational_levels": [Resource.Level.JHS, Resource.Level.SHS],
        "description": "Original sample chapters introducing cells, habitats, and responsible observation.",
        "content": (
            "Living things need resources from their surroundings. Plants use light, "
            "water, and air to grow; animals obtain energy by eating plants or other animals. "
            "A habitat is the place where an organism finds the conditions it needs.\n\n"
            "A cell is a basic building block of living organisms. Some organisms consist "
            "of one cell, while plants and animals are made of many specialised cells.\n\n"
            "When studying a habitat, record what you observe without disturbing organisms. "
            "A simple table can list the organism, where it was found, and the conditions nearby."
        ),
    },
    {
        "title": "Sample English Textbook: Reading and Writing",
        "slug": "sample-english-reading-writing",
        "subject": "English",
        "educational_levels": [Resource.Level.PRIMARY],
        "description": "Original reading comprehension, vocabulary, and clear writing practice.",
        "content": (
            "A paragraph usually develops one main idea. The first sentence may introduce "
            "that idea, while the other sentences add details, examples, or explanations.\n\n"
            "When you meet an unfamiliar word, read the surrounding sentences for clues. "
            "Then check a trusted dictionary and write a sentence of your own using the word.\n\n"
            "Before writing, decide who will read your work and what you want them to learn. "
            "Use clear sentences, organise related ideas together, and reread your draft."
        ),
    },
    {
        "title": "Sample Computing Textbook: Digital Foundations",
        "slug": "sample-computing-digital-foundations",
        "subject": "Computing",
        "educational_levels": [Resource.Level.PRIMARY, Resource.Level.JHS],
        "description": "Original sample chapters on algorithms, data, and safe use of digital devices.",
        "content": (
            "An algorithm is a clear sequence of steps for solving a problem. A useful "
            "algorithm has an order, gives enough detail, and can be tested with different inputs.\n\n"
            "A computer stores information as data. Files should have clear names and be "
            "organised so they can be found again. Keep a backup of important work in a "
            "separate, trusted location.\n\n"
            "Protect accounts with unique passwords and never share verification codes. "
            "Check the sender and destination before opening an unexpected link or attachment."
        ),
    },
    {
        "title": "Sample Ghanaian History Textbook: Sources and Timelines",
        "slug": "sample-ghanaian-history-sources",
        "subject": "History",
        "educational_levels": [Resource.Level.SHS],
        "description": "Original activities for comparing historical sources and building timelines.",
        "content": (
            "Historical evidence can include written records, oral accounts, objects, "
            "photographs, and maps. Each source was created by someone, at a particular "
            "time, for a particular purpose.\n\n"
            "A timeline places events in chronological order. It helps show sequence, but "
            "a historian must also use evidence to explain causes, consequences, and change.\n\n"
            "When two accounts differ, compare who created them and what evidence each uses. "
            "Ask what other perspectives or sources could help build a fuller explanation."
        ),
    },
    {
        "title": "Sample Business Studies Textbook: Ideas and Enterprise",
        "slug": "sample-business-enterprise",
        "subject": "Business",
        "educational_levels": [Resource.Level.SHS],
        "description": "Original sample lessons on customer needs, simple budgets, and testing business ideas.",
        "content": (
            "A business idea is stronger when it responds to a real need. Talk with potential "
            "customers and listen carefully before deciding what product or service to offer.\n\n"
            "A simple budget lists expected income and costs. If costs are greater than "
            "income, review the plan before spending money. Keep receipts and update records regularly.\n\n"
            "Test a small version of an idea first. Decide what you hope to learn, ask for "
            "feedback, and use the evidence to improve the offer."
        ),
    },
    {
        "title": "Sample Research Skills Textbook: Finding Reliable Evidence",
        "slug": "sample-research-reliable-evidence",
        "subject": "Research skills",
        "educational_levels": [Resource.Level.TERTIARY],
        "description": "Original guidance on research questions, evaluating sources, and recording citations.",
        "content": (
            "A focused research question identifies a topic and can be answered with "
            "evidence. Before collecting information, check that the question is specific "
            "enough for the time and resources available.\n\n"
            "Evaluate a source by considering its author, evidence, publication date, and "
            "purpose. Compare important claims with independent sources rather than relying "
            "on a single result.\n\n"
            "Record the author or organisation, title, publication date, and link for each "
            "source. Cite other people's ideas and words, and distinguish evidence from your own conclusions."
        ),
    },
    {
        "title": "Sample STEM Textbook: Energy and Everyday Design",
        "slug": "sample-stem-energy-design",
        "subject": "Engineering",
        "educational_levels": [Resource.Level.ALL],
        "description": "Original sample activities about energy, observation, and designing useful solutions.",
        "content": (
            "Energy can be transferred from one object or system to another. In a simple "
            "investigation, identify what changes and use measurements or observations to "
            "describe the result.\n\n"
            "Engineers begin by understanding a need and the limits of a design. They sketch "
            "possible solutions, choose materials, build a small model, and test whether it works.\n\n"
            "A fair test changes one factor at a time while keeping other conditions similar. "
            "Record results clearly, improve the design, and explain what the evidence shows."
        ),
    },
]


class Command(BaseCommand):
    help = "Load original sample textbook resources for local development and testing."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Sample books are for development only; enable DJANGO_DEBUG to load them.")

        for book in SAMPLE_BOOKS:
            levels = book["educational_levels"]
            defaults = {
                key: value
                for key, value in book.items()
                if key != "educational_levels"
            }
            resource, _ = Resource.objects.update_or_create(
                slug=book["slug"],
                defaults={
                    **defaults,
                    "resource_format": Resource.Format.TEXTBOOK,
                    "license_name": "Original Community Learning Hub sample content",
                    "is_open_access": True,
                    "is_free": True,
                    "is_approved": True,
                },
            )
            resource.educational_levels.set(
                ResourceLevel.objects.filter(code__in=levels)
            )

        self.stdout.write(self.style.SUCCESS(f"Loaded {len(SAMPLE_BOOKS)} sample books."))
