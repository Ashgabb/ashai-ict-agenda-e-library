from django.core.management.base import BaseCommand

from portal.models import CurriculumFramework, CurriculumGrade, CurriculumSubject


MINISTRY_CURRICULUM_PORTAL = "https://curriculumresources.edu.gh/"
NACCA_HOME = "https://nacca.gov.gh/"
SHS_YEAR_PAGES = {
    "SHS1": "https://curriculumresources.edu.gh/year1/",
    "SHS2": "https://curriculumresources.edu.gh/year2/",
    "SHS3": "https://curriculumresources.edu.gh/year3/",
}

SHS_SUBJECTS = (
    "Additional Mathematics",
    "Agricultural Science",
    "Agriculture",
    "Applied Technology",
    "Arabic",
    "Art and Design Foundation",
    "Arts and Design Studio",
    "Aviation and Aerospace Engineering",
    "Biology",
    "Biomedical Science",
    "Business Management",
    "Accounting",
    "Chemistry",
    "Computing",
    "Core Physical Education and Health (PEH)",
    "Design and Communication Technology",
    "Economics",
    "Elective Physical Education and Health (PEH)",
    "Engineering",
    "English Language",
    "Geography",
    "Government",
    "History",
    "Management in Living",
    "Food and Nutrition",
    "Clothing and Textiles",
    "Information Communication Technology (ICT)",
    "Intervention English",
    "Intervention Mathematics",
    "Literature-in-English",
    "Manufacturing Engineering",
    "Mathematics",
    "Music",
    "Performing Arts",
    "Physics",
    "Religious Studies (Islamic)",
    "Religious Studies (Christian)",
    "Robotics",
    "General Science",
    "Religious and Moral Education",
    "Social Studies",
    "Spanish",
    "French",
)
SHS2_SUBJECTS = (
    "Additional Mathematics",
    "Agricultural Science",
    "Agriculture",
    "Automotive and Metal Technology",
    "Building Construction and Wood Technology",
    "Electrical and Electronic Technology",
    "Arabic",
    "Art and Design Foundation",
    "Arts and Design Studio",
    "Aviation and Aerospace Engineering",
    "Biology",
    "Biomedical Science",
    "Accounting",
    "Business Management",
    "Chemistry",
    "Christian Religious Studies",
    "Computing",
    "Core Physical Education and Health (PEH)",
    "Design and Communication Technology",
    "Economics",
    "Elective Physical Education and Health (PEH)",
    "Engineering",
    "English Language",
    "French",
    "General Science",
    "Geography",
    "Ghanaian Language",
    "Government",
    "History",
    "Clothing and Textiles",
    "Food and Nutrition",
    "Management in Living",
    "Information Communication Technology (ICT)",
    "Islamic Religious Studies",
    "Literature-in-English",
    "Manufacturing Engineering",
    "Mathematics",
    "Music",
    "Performing Arts",
    "Physics",
    "Religious and Moral Education",
    "Robotics",
    "Social Studies",
    "Spanish",
)
SHS3_SUBJECTS = (
    "Additional Mathematics",
    "Agricultural Science",
    "Agriculture",
    "Automotive and Metal Technology",
    "Building Construction and Wood Technology",
    "Electrical and Electronic Technology",
    "Arabic",
    "Art and Design Foundation",
    "Arts and Design Studio",
    "Aviation and Aerospace Engineering",
    "Biology",
    "Biomedical Science",
    "Accounting",
    "Business Management",
    "Chemistry",
    "Religious Studies (Christian)",
    "Religious Studies (Islamic)",
    "Computing",
    "Core Physical Education and Health (PEH)",
    "Design and Communication Technology",
    "Economics",
    "Elective Physical Education and Health (PEH)",
    "Engineering",
    "English Language",
    "French",
    "General Science",
    "Geography",
    "Ghanaian Language",
    "Government",
    "History",
    "Clothing and Textiles",
    "Food and Nutrition",
    "Management in Living",
    "Information Communication Technology (ICT)",
    "Intervention English",
    "Intervention Mathematics",
    "Literature-in-English",
    "Manufacturing Engineering",
    "Mathematics",
    "Music",
    "Performing Arts",
    "Physics",
    "Religious and Moral Education",
    "Robotics",
    "Social Studies",
    "Spanish",
)
SHS_SUBJECTS_BY_GRADE = {
    "SHS1": SHS_SUBJECTS,
    "SHS2": SHS2_SUBJECTS,
    "SHS3": SHS3_SUBJECTS,
}

BASIC_SUBJECTS = {
    "KG": (
        "Language and Literacy",
        "Numeracy",
        "Our World and Our People",
        "Religious and Moral Education",
        "Creative Arts",
        "Physical Development",
    ),
    "PRIMARY": (
        "English Language",
        "Mathematics",
        "Science",
        "Ghanaian Language",
        "Our World and Our People",
        "Computing",
        "French",
        "Religious and Moral Education",
        "Creative Arts and Design",
        "Physical Education",
    ),
    "JHS": (
        "English Language",
        "Mathematics",
        "Science",
        "Social Studies",
        "Computing",
        "Career Technology",
        "Creative Arts and Design",
        "Ghanaian Language",
        "French",
        "Religious and Moral Education",
        "Physical Education",
    ),
}

CATALOGUE_SUBJECTS = {
    "English Language": "English",
    "General Science": "Science",
    "Numeracy": "Mathematics",
    "Business Management": "Business",
}


class Command(BaseCommand):
    help = "Load the GES/NaCCA grade and subject directory with links to official sources."

    def handle(self, *args, **options):
        definitions = [
            {
                "level": CurriculumFramework.Level.KG,
                "name": "NaCCA Kindergarten Curriculum",
                "version": "Starter directory; verify current grade-specific syllabus with NaCCA.",
                "official_url": NACCA_HOME,
                "grades": [("KG1", "Kindergarten 1"), ("KG2", "Kindergarten 2")],
            },
            {
                "level": CurriculumFramework.Level.PRIMARY,
                "name": "NaCCA Primary Curriculum",
                "version": "Starter directory; verify current grade-specific syllabus with NaCCA.",
                "official_url": NACCA_HOME,
                "grades": [(f"P{year}", f"Primary {year}") for year in range(1, 7)],
            },
            {
                "level": CurriculumFramework.Level.JHS,
                "name": "NaCCA Junior High Curriculum",
                "version": "Starter directory; verify current grade-specific syllabus with NaCCA.",
                "official_url": NACCA_HOME,
                "grades": [(f"JHS{year}", f"JHS {year}") for year in range(1, 4)],
            },
            {
                "level": CurriculumFramework.Level.SHS,
                "name": "Ministry of Education Secondary Education Curriculum",
                "version": "Subjects listed on Ministry curriculum microsite.",
                "official_url": MINISTRY_CURRICULUM_PORTAL,
                "grades": [(f"SHS{year}", f"SHS Year {year}") for year in range(1, 4)],
            },
        ]

        subject_count = 0
        grade_count = 0
        for framework_position, definition in enumerate(definitions, start=1):
            framework, _ = CurriculumFramework.objects.update_or_create(
                level=definition["level"],
                defaults={
                    "name": definition["name"],
                    "official_url": definition["official_url"],
                    "version": definition["version"],
                    "position": framework_position,
                },
            )
            for position, (grade_code, grade_name) in enumerate(definition["grades"], start=1):
                source_url = (
                    SHS_YEAR_PAGES[grade_code]
                    if grade_code in SHS_YEAR_PAGES
                    else definition["official_url"]
                )
                grade, _ = CurriculumGrade.objects.update_or_create(
                    framework=framework,
                    code=grade_code,
                    defaults={
                        "name": grade_name,
                        "source_url": source_url,
                        "position": position,
                    },
                )
                grade_count += 1
                subject_names = (
                    SHS_SUBJECTS_BY_GRADE[grade_code]
                    if definition["level"] == CurriculumFramework.Level.SHS
                    else BASIC_SUBJECTS[
                        "KG" if grade_code.startswith("KG") else definition["level"].upper()
                    ]
                )
                for subject_position, subject_name in enumerate(subject_names, start=1):
                    CurriculumSubject.objects.update_or_create(
                        grade=grade,
                        name=subject_name,
                        defaults={
                            "catalogue_subject": CATALOGUE_SUBJECTS.get(subject_name, subject_name),
                            "source_url": source_url,
                            "position": subject_position,
                        },
                    )
                    subject_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Loaded curriculum directory for {grade_count} grades "
                f"and {subject_count} grade-subject entries."
            )
        )
