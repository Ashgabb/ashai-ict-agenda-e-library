"use strict";

const resources = [
  {
    id: "math-jhs",
    title: "Core Mathematics: Number & Algebra",
    subject: "Mathematics",
    level: "JHS",
    type: "Study guide",
    label: "12 min read",
    color: "blue",
    icon: "∑",
    description: "A friendly JHS revision guide to number patterns, fractions, ratios and introductory algebra.",
    content: [
      ["Start with number sense", "A fraction describes equal parts of a whole. To add or subtract fractions, first express them with a common denominator. For example, 1/3 + 1/6 = 2/6 + 1/6 = 3/6 = 1/2."],
      ["A first look at algebra", "An algebraic expression uses letters to represent numbers. If x + 7 = 12, subtract 7 from both sides to find x = 5. Whatever you do to one side of an equation, do to the other."],
      ["Try it yourself", "A recipe uses 2 cups of flour for every 3 cups of water. Write the ratio of flour to water, then work out how much flour is needed for 9 cups of water."]
    ]
  },
  {
    id: "science-shs",
    title: "Integrated Science: Practical Investigations",
    subject: "Science",
    level: "SHS",
    type: "Textbook",
    label: "Chapter 03",
    color: "green",
    icon: "⚗",
    description: "Build confidence in planning fair tests, recording observations and explaining evidence.",
    content: [
      ["Ask a testable question", "A useful investigation begins with one clear question. Identify the factor you will change, the result you will measure and the conditions you will keep the same."],
      ["Make observations carefully", "Record measurements with units and note observations as they happen. A table with a heading for each variable makes results easier to compare."],
      ["Explain your evidence", "Describe the pattern in your results before suggesting why it happened. Distinguish what you observed from what you infer, and mention sources of uncertainty."]
    ]
  },
  {
    id: "english-primary",
    title: "Reading for Meaning: A Learner's Guide",
    subject: "English",
    level: "Primary",
    type: "Study guide",
    label: "8 min read",
    color: "coral",
    icon: "Aa",
    description: "Simple strategies to understand a passage, learn new words and share what you think.",
    content: [
      ["Before you read", "Look at the title and any pictures. Ask yourself what the text might be about and what you already know."],
      ["While you read", "Pause after a paragraph. Say its main idea in your own words. Use the sentences around an unfamiliar word to make a thoughtful guess."],
      ["After you read", "Find one detail that supports the main idea. Ask a question the text made you curious about, then explain your answer with evidence."]
    ]
  },
  {
    id: "ghana-history",
    title: "A Short Introduction to Ghana's History",
    subject: "History",
    level: "SHS",
    type: "Textbook",
    label: "Chapter 01",
    color: "gold",
    icon: "⌂",
    description: "A study resource for exploring Ghana's past through timelines, sources and multiple perspectives.",
    content: [
      ["Read history through sources", "Historical sources include written records, oral accounts, objects, photographs and maps. Each source reflects who created it, when it was made and what it was made for."],
      ["Build a timeline", "Put events in chronological order, then look for connections. A timeline helps show sequence; explaining causes and consequences takes further investigation."],
      ["Think critically", "Compare sources rather than relying on one account. Ask what each source includes, whose viewpoint it represents and what other evidence could help."]
    ]
  },
  {
    id: "computing-primary",
    title: "Computing Basics: Think Like a Programmer",
    subject: "Computing",
    level: "Primary",
    type: "Practice set",
    label: "6 activities",
    color: "lilac",
    icon: "JS",
    description: "Practise sequencing, patterns and clear instructions with everyday problem-solving activities.",
    content: [
      ["Put steps in order", "An algorithm is a set of instructions for completing a task. Write the steps for packing a school bag in an order another person could follow."],
      ["Spot a pattern", "Computers can repeat instructions. Find the rule in 2, 4, 8, 16, then describe what the next number should be and why."],
      ["Debug your instructions", "If a friend cannot follow your steps, find the part that is unclear or missing. Testing and improving instructions is a normal part of computing."]
    ]
  },
  {
    id: "research-tertiary",
    title: "Getting Started with Academic Research",
    subject: "Research skills",
    level: "Tertiary",
    type: "Research",
    label: "15 min read",
    color: "navy",
    icon: "⌕",
    description: "A practical introduction to research questions, reliable sources and responsible note-taking.",
    content: [
      ["Shape a useful question", "A focused research question names a topic, a group or setting, and a relationship you can investigate. Check that you can answer it with evidence available to you."],
      ["Evaluate a source", "Consider the author's expertise, the evidence offered, the publication date and the purpose of the material. Confirm important claims with another credible source."],
      ["Keep a clear record", "Write notes in your own words and record the details needed to find each source again. Cite ideas and quotations that are not your own."]
    ]
  },
  {
    id: "business-shs",
    title: "Business Basics: From Idea to First Customer",
    subject: "Business",
    level: "SHS",
    type: "Study guide",
    label: "10 min read",
    color: "orange",
    icon: "↗",
    description: "Explore how to understand a customer need, test a small idea and plan your first steps.",
    content: [
      ["Begin with a need", "Talk with people who might use your product or service. Ask about the challenge they experience instead of assuming you already know the answer."],
      ["Test a simple version", "A small, low-cost test can help you learn before investing more. Decide what you want to find out and how you will recognise a useful result."],
      ["Keep basic records", "Track money coming in and going out. A simple record helps you understand costs, set a fair price and make informed decisions."]
    ]
  },
  {
    id: "digital-literacy",
    title: "Digital Citizenship & Online Safety",
    subject: "Digital literacy",
    level: "All levels",
    type: "Research",
    label: "9 min read",
    color: "teal",
    icon: "◎",
    description: "Learn to protect your privacy, check information and treat others respectfully online.",
    content: [
      ["Protect personal information", "Share only information that is needed. Use a unique password for each account where possible, and never share a verification code with someone who contacts you unexpectedly."],
      ["Check before you share", "Pause when a message feels urgent or surprising. Look for the original source, check its date and compare the claim with trustworthy references."],
      ["Be kind and responsible", "Communicate respectfully, ask permission before sharing someone else's work or image, and report content that makes you feel unsafe."]
    ]
  }
];

const courses = [
  { id: "digital-basics", title: "Digital Skills for Everyday Life", topic: "DIGITAL LITERACY", level: "Beginner friendly", lessons: "8 short lessons", color: "course-lime", icon: "⌘", description: "Build confidence with devices, the web, email and safe everyday digital habits." },
  { id: "web-starter", title: "Your First Steps in Web Design", topic: "COMPUTING", level: "Beginner", lessons: "6 lessons · Learn at your pace", color: "course-lilac", icon: "JS", description: "Discover how HTML and CSS work together to create a simple web page." },
  { id: "small-business", title: "Starting a Small Business", topic: "ENTREPRENEURSHIP", level: "All levels", lessons: "5 practical modules", color: "course-peach", icon: "↗", description: "Turn a useful idea into a simple plan you can test with your community." }
];
let courseCatalog = courses;

const researchTopics = {
  "research-skills": {
    title: "A starter guide to research",
    subject: "Research skills · All levels",
    description: "A clear starting point for asking questions and finding useful evidence.",
    content: [
      ["Begin with curiosity", "Choose a topic that matters to you, then turn it into one question you can investigate. A focused question helps you decide what information to collect."],
      ["Look beyond the first result", "Search for material from libraries, universities, public institutions and recognised organisations. Compare sources and check when they were published."],
      ["Share what you learn", "Organise your notes, explain where information came from and be honest about what you could not confirm."]
    ]
  },
  "digital-citizenship": {
    title: "Digital citizenship & media literacy",
    subject: "Digital literacy · All levels",
    description: "A short guide to checking online information and participating safely.",
    content: [
      ["Pause and check", "Before forwarding a surprising claim, look for the original publisher, date and supporting evidence. Search for independent confirmation."],
      ["Notice how it makes you feel", "Urgency and strong emotion can make people share quickly. Taking a moment to check can prevent the spread of misinformation."],
      ["Respect others online", "Protect private information and ask permission before sharing another person's writing, image or personal details."]
    ]
  },
  "open-learning": {
    title: "Finding open learning resources",
    subject: "Open education · All levels",
    description: "Learn how to find useful learning materials and check their permissions.",
    content: [
      ["Search trusted collections", "Try educational institutions, libraries, public agencies and recognised open-education repositories. Check who created each resource."],
      ["Check permission before reuse", "A resource being visible online does not automatically make it free to copy. Look for a licence and follow its conditions."],
      ["Keep a source record", "Write down the title, author or organisation, link, date and licence so you can cite and revisit the material."]
    ]
  }
};

const researchResources = Object.entries(researchTopics).map(([id, topic]) => ({
  ...topic,
  id,
  subject: topic.subject.split(" · ")[0],
  level: "All levels",
  type: "Research",
  label: "5 min read",
  color: "teal",
  icon: "⌕"
}));
let catalog = [...resources, ...researchResources];
const grid = document.querySelector("#resource-grid");
const courseGrid = document.querySelector("#course-grid");
const courseDialog = document.querySelector("#course-dialog");
const coursePrimaryAction = document.querySelector("#course-primary-action");
const searchInput = document.querySelector("#global-search");
const emptyState = document.querySelector("#empty-state");
const typeButtons = [...document.querySelectorAll(".filter-chip")];
const levelFilter = document.querySelector("#level-filter");
const curriculumLevel = document.querySelector("#curriculum-level");
const curriculumGrade = document.querySelector("#curriculum-grade");
const curriculumSubjectGrid = document.querySelector("#curriculum-subject-grid");
const savedCount = document.querySelector("#saved-count");
const downloadCount = document.querySelector("#download-count");
const toast = document.querySelector("#toast");
const dialog = document.querySelector("#resource-dialog");
const savedResources = new Set();
const offlineResources = new Set();
const enrolledCourses = new Set();
const offlineResourceCatalog = new Map();
let activeType = "All";
let activeCurriculumSubject = "";
let curriculumFrameworks = [];
let activeResource = null;
let activeCourse = null;
let toastTimeout;
let apiCatalogActive = false;
let apiCoursesActive = false;
let catalogPage = 1;
let catalogPages = 1;
let coursePage = 1;
let coursePages = 1;
let resourceRequestController = null;
let courseRequestController = null;
let searchTimeout;
const savedResourceCatalog = new Map();
document.querySelector("#resource-count").textContent = String(catalog.length);

document.querySelector("#today-date").textContent = new Intl.DateTimeFormat("en-GH", {
  weekday: "long",
  month: "long",
  day: "numeric",
  year: "numeric"
}).format(new Date()).toUpperCase();

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => toast.classList.remove("show"), 2600);
}

function updateOfflineStatus() {
  const total = offlineResources.size;
  document.querySelector("#offline-total").textContent = String(total);
  downloadCount.textContent = String(total);
  document.querySelector("#offline-progress").style.width = `${Math.min(total * 18, 100)}%`;
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[character]);
}

function csrfToken() {
  const cookie = document.cookie.split("; ").find((item) => item.startsWith("csrftoken="));
  return cookie ? decodeURIComponent(cookie.slice("csrftoken=".length)) : "";
}

function apiResource(resource) {
  const formatLabels = {
    textbook: "Textbook",
    study_guide: "Study guide",
    research: "Research",
    practice: "Practice set",
    video: "Video lesson"
  };
  const levelLabels = {
    kg: "Kindergarten",
    primary: "Primary",
    jhs: "JHS",
    shs: "SHS",
    tertiary: "Tertiary",
    all: "All levels"
  };
  const palette = {
    textbook: "blue",
    study_guide: "green",
    research: "navy",
    practice: "lilac",
    video: "coral"
  };
  const label = formatLabels[resource.resource_type] || "Learning resource";
  const levels = Array.isArray(resource.educational_levels) && resource.educational_levels.length
    ? resource.educational_levels.map((level) => levelLabels[level] || level)
    : [levelLabels[resource.educational_level] || resource.level_label || "All levels"];
  const videoContent = resource.video_url ? [["Video lesson", resource.video_url]] : [];
  return {
    id: String(resource.id),
    slug: resource.slug,
    title: resource.title,
    subject: resource.subject,
    level: levels.join(" · "),
    levels,
    type: label,
    label: resource.download_url ? "Downloadable" : "Learning resource",
    color: palette[resource.resource_type] || "teal",
    icon: resource.subject.slice(0, 2).toUpperCase(),
    description: resource.description,
    cover_url: resource.cover_image_url || null,
    content: [["Resource overview", resource.content || resource.description], ...videoContent],
    download_url: resource.download_url,
    is_pdf: resource.is_pdf,
    read_url: resource.read_url,
    video_url: resource.video_url,
    serverBacked: true
  };
}

function apiCourse(course, index) {
  const courseColors = ["course-lime", "course-lilac", "course-peach"];
  const priceLabel = course.is_paid ? `GH₵${course.price_ghs}` : "Free";
  return {
    id: course.slug,
    slug: course.slug,
    title: course.title,
    topic: course.subject.toUpperCase(),
    level: course.level_label,
    lessonCount: course.lesson_count,
    lessonSummary: `${course.lesson_count} lessons · ${priceLabel}`,
    priceGhs: course.price_ghs,
    priceLabel,
    isPaid: Boolean(course.is_paid),
    instructor: course.instructor,
    curriculum: course.lessons || [],
    color: courseColors[index % courseColors.length],
    icon: course.subject.slice(0, 2).toUpperCase(),
    description: course.description,
    serverBacked: true
  };
}

function apiResourceQuery(page) {
  const params = new URLSearchParams({ page: String(page), page_size: "100" });
  const query = searchInput.value.trim();
  if (query) params.set("search", query);
  if (activeCurriculumSubject) params.set("subject", activeCurriculumSubject);

  const formats = {
    Textbook: "textbook",
    "Study guide": "study_guide",
    Research: "research",
    "Practice set": "practice",
    "Video lesson": "video"
  };
  if (formats[activeType]) params.set("type", formats[activeType]);

  const levels = {
    Kindergarten: "kg",
    Primary: "primary",
    JHS: "jhs",
    SHS: "shs",
    Tertiary: "tertiary",
    "All levels": "all"
  };
  if (levels[levelFilter.value]) params.set("level", levels[levelFilter.value]);
  return params;
}

async function loadServerResources(page = 1, append = false) {
  if (resourceRequestController) resourceRequestController.abort();
  const controller = new AbortController();
  resourceRequestController = controller;
  const response = await fetch(`/api/v1/resources/?${apiResourceQuery(page)}`, {
    credentials: "same-origin",
    headers: { Accept: "application/json" },
    signal: controller.signal
  });
  if (!response.ok) throw new Error(`Resource catalogue request failed (${response.status}).`);

  const result = await response.json();
  const nextResources = result.results.map(apiResource);
  if (resourceRequestController !== controller) return;
  catalog = append ? [...catalog, ...nextResources] : nextResources;
  catalogPage = result.page;
  catalogPages = result.pages;
  apiCatalogActive = true;
  document.querySelector("#resource-count").textContent = String(result.count);
  renderResources();
}

async function loadServerCourses(page = 1, append = false) {
  if (courseRequestController) courseRequestController.abort();
  const controller = new AbortController();
  courseRequestController = controller;
  const params = new URLSearchParams({ page: String(page), page_size: "100" });
  const query = searchInput.value.trim();
  if (query) params.set("search", query);
  const response = await fetch(`/api/v1/courses/?${params}`, {
    credentials: "same-origin",
    headers: { Accept: "application/json" },
    signal: controller.signal
  });
  if (!response.ok) throw new Error(`Course catalogue request failed (${response.status}).`);

  const result = await response.json();
  const nextCourses = result.results.map(apiCourse);
  if (courseRequestController !== controller) return;
  courseCatalog = append ? [...courseCatalog, ...nextCourses] : nextCourses;
  coursePage = result.page;
  coursePages = result.pages;
  apiCoursesActive = true;
  renderCourses();
}

async function loadCurriculumDirectory() {
  const response = await fetch("/api/v1/curriculum/", {
    credentials: "same-origin",
    headers: { Accept: "application/json" }
  });
  if (!response.ok) throw new Error(`Curriculum directory request failed (${response.status}).`);

  const result = await response.json();
  curriculumFrameworks = result.frameworks;
  if (curriculumFrameworks.length === 0) {
    document.querySelector("#curriculum-empty-state").hidden = false;
    return;
  }
  if (!curriculumFrameworks.some((framework) => framework.level === curriculumLevel.value)) {
    curriculumLevel.value = curriculumFrameworks[0].level;
  }
  await updateCurriculumGrades();
}

async function updateCurriculumGrades() {
  const framework = curriculumFrameworks.find((item) => item.level === curriculumLevel.value);
  const sourceLink = document.querySelector("#curriculum-source-link");
  const frameworkNote = document.querySelector("#curriculum-framework-note");
  curriculumGrade.replaceChildren();

  if (!framework) {
    curriculumGrade.disabled = true;
    sourceLink.href = "https://nacca.gov.gh/";
    frameworkNote.textContent = "";
    curriculumSubjectGrid.replaceChildren();
    document.querySelector("#curriculum-empty-state").hidden = false;
    return;
  }

  sourceLink.href = framework.official_url;
  frameworkNote.textContent = framework.version
    ? `${framework.name} · ${framework.version}`
    : framework.name;
  framework.grades.forEach((grade) => {
    const option = document.createElement("option");
    option.value = String(grade.id);
    option.textContent = grade.name;
    curriculumGrade.append(option);
  });
  curriculumGrade.disabled = framework.grades.length === 0;
  if (framework.grades.length) await loadCurriculumGrade(framework.grades[0].id);
  else {
    curriculumSubjectGrid.replaceChildren();
    document.querySelector("#curriculum-empty-state").hidden = false;
  }
}

async function loadCurriculumGrade(gradeId) {
  const response = await fetch(`/api/v1/curriculum/grades/${encodeURIComponent(gradeId)}/`, {
    credentials: "same-origin",
    headers: { Accept: "application/json" }
  });
  if (!response.ok) throw new Error(`Curriculum grade request failed (${response.status}).`);
  const grade = await response.json();
  document.querySelector("#curriculum-source-link").href = grade.source_url;
  document.querySelector("#curriculum-framework-note").textContent = grade.framework_version
    ? `${grade.framework} · ${grade.framework_version}`
    : grade.framework;
  renderCurriculumSubjects(grade);
}

function renderCurriculumSubjects(grade) {
  curriculumSubjectGrid.innerHTML = grade.subjects.map((subject) => `
    <article class="curriculum-subject-card">
      <h3>${escapeHtml(subject.name)}</h3>
      <span class="curriculum-subject-meta">${subject.indicator_count} curriculum indicators · ${subject.resource_count} mapped resources</span>
      <div class="curriculum-subject-actions">
        <button type="button" data-curriculum-indicators="${subject.id}">View standards</button>
        <a href="${escapeHtml(subject.source_url)}" target="_blank" rel="noopener noreferrer">Official source ↗</a>
        <button type="button" data-curriculum-browse="${subject.id}">Find resources</button>
      </div>
    </article>
  `).join("");
  curriculumSubjectGrid.hidden = grade.subjects.length === 0;
  document.querySelector("#curriculum-empty-state").hidden = grade.subjects.length !== 0;
}

async function openCurriculumSubject(subjectId) {
  const response = await fetch(`/api/v1/curriculum/subjects/${encodeURIComponent(subjectId)}/`, {
    credentials: "same-origin",
    headers: { Accept: "application/json" }
  });
  if (!response.ok) throw new Error(`Curriculum subject request failed (${response.status}).`);
  const subject = await response.json();
  activeResource = null;
  document.querySelector("#dialog-kicker").textContent = `${subject.framework} · ${subject.grade}`;
  document.querySelector("#dialog-subject").textContent = subject.name;
  document.querySelector("#dialog-title").textContent = "Curriculum standards";
  document.querySelector("#dialog-description").textContent = subject.indicators.length
    ? "Learning indicators added by the platform curriculum administrators."
    : "Detailed standards have not been added here yet. Use the official source to check the current curriculum.";
  const indicatorSections = subject.indicators.map((indicator) => `
    <section>
      <h3>${escapeHtml(indicator.strand)}${indicator.sub_strand ? ` · ${escapeHtml(indicator.sub_strand)}` : ""}</h3>
      <p>${escapeHtml(indicator.statement)}</p>
      ${indicator.indicator_code ? `<p><strong>${escapeHtml(indicator.indicator_code)}</strong></p>` : ""}
    </section>
  `).join("");
  document.querySelector("#dialog-content").innerHTML = `${indicatorSections}<p><a href="${escapeHtml(subject.source_url)}" target="_blank" rel="noopener noreferrer">Open the official curriculum source ↗</a></p>`;
  document.querySelector("#dialog-download").hidden = true;
  document.querySelector("#dialog-save").hidden = true;
  dialog.showModal();
}

async function loadAccountState() {
  const response = await fetch("/api/v1/me/", {
    credentials: "same-origin",
    headers: { Accept: "application/json" }
  });
  if (response.status === 401) return;
  if (!response.ok) throw new Error(`Account request failed (${response.status}).`);

  const account = await response.json();
  account.enrollments.forEach((enrollment) => enrolledCourses.add(enrollment.course__slug));
  const savedResponse = await fetch("/api/v1/library/saved/", {
    credentials: "same-origin",
    headers: { Accept: "application/json" }
  });
  if (!savedResponse.ok) throw new Error(`Saved library request failed (${savedResponse.status}).`);
  const saved = await savedResponse.json();
  saved.results.forEach((resource) => {
    savedResources.add(String(resource.id));
    savedResourceCatalog.set(String(resource.id), apiResource(resource));
  });
  savedCount.textContent = String(savedResources.size);
  renderResources();
  renderCourses();
}

async function loadBackendData() {
  if (window.location.protocol === "file:") return;
  try {
    const requests = [loadServerResources(), loadServerCourses(), loadCurriculumDirectory()];
    if (document.body.dataset.authenticated === "true") requests.push(loadAccountState());
    await Promise.all(requests);
  } catch (error) {
    console.error("Unable to load the live learning hub data.", error);
    showToast("Live data could not be loaded. Showing the sample catalogue.");
  }
}

function scheduleServerSearch() {
  clearTimeout(searchTimeout);
  searchTimeout = setTimeout(() => {
    const requests = [];
    if (apiCatalogActive && activeType !== "Saved" && activeType !== "Downloaded") {
      requests.push(loadServerResources());
    }
    if (apiCoursesActive) requests.push(loadServerCourses());
    Promise.all(requests).catch((error) => {
      if (error.name === "AbortError") return;
      console.error("Unable to search the learning hub.", error);
      showToast("Search could not reach the live catalogue. Please try again.");
    });
  }, 250);
}

function renderResources() {
  const query = searchInput.value.trim().toLowerCase();
  const level = levelFilter.value;
  const supplementalResources = activeType === "Saved"
    ? savedResourceCatalog.values()
    : activeType === "Downloaded"
      ? offlineResourceCatalog.values()
      : [];
  const availableResources = [...new Map([...catalog, ...supplementalResources].map((resource) => [resource.id, resource])).values()];
  const matchingResources = availableResources.filter((resource) => {
    const matchesType = activeType === "All"
      || (activeType === "Saved" && savedResources.has(resource.id))
      || (activeType === "Downloaded" && offlineResources.has(resource.id))
      || resource.type === activeType;
    const resourceLevels = Array.isArray(resource.levels) && resource.levels.length
      ? resource.levels
      : [resource.level];
    const matchesLevel = level === "All"
      || resourceLevels.includes(level)
      || resourceLevels.includes("All levels");
    const matchesCurriculumSubject = !activeCurriculumSubject
      || resource.subject.toLowerCase() === activeCurriculumSubject.toLowerCase();
    const searchableText = `${resource.title} ${resource.subject} ${resourceLevels.join(" ")} ${resource.type} ${resource.description}`.toLowerCase();
    return matchesType && matchesLevel && matchesCurriculumSubject && (!query || searchableText.includes(query));
  });

  grid.innerHTML = matchingResources.map((resource) => {
    const saved = savedResources.has(resource.id);
    const downloaded = offlineResources.has(resource.id);
    const cover = resource.cover_url
      ? `<img class="resource-cover-image" src="${escapeHtml(resource.cover_url)}" alt="" loading="lazy" decoding="async">`
      : `<span class="resource-cover-icon" aria-hidden="true">${escapeHtml(resource.icon)}</span>`;
    return `
      <article class="resource-card">
        <div class="resource-visual resource-${escapeHtml(resource.color)}${resource.cover_url ? " has-cover" : ""}">
          <span class="resource-type">${escapeHtml(resource.type)}</span>
          ${cover}
          <span class="resource-level">${escapeHtml(resource.level)}</span>
          <button class="save-button${saved ? " saved" : ""}" type="button" data-save="${escapeHtml(resource.id)}" aria-label="${saved ? "Remove from" : "Save to"} my library" aria-pressed="${saved}">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" /></svg>
          </button>
        </div>
        <div class="resource-info">
          <div class="resource-subject"><span class="subject-dot dot-${escapeHtml(resource.color)}"></span>${escapeHtml(resource.subject)}</div>
          <h3>${escapeHtml(resource.title)}</h3>
          <p>${escapeHtml(resource.description)}</p>
          <div class="resource-card-footer">
            <span class="resource-label">${escapeHtml(resource.label)}</span>
            <div class="resource-actions">
              <button class="read-button" type="button" data-read="${escapeHtml(resource.id)}">Read <span aria-hidden="true">↗</span></button>
              <button class="download-button${downloaded ? " downloaded" : ""}" type="button" data-download="${escapeHtml(resource.id)}" aria-label="${downloaded ? "Download again" : "Download for offline"}" title="Download for offline">
                <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m0 0 4-4m-4 4-4-4M5 17v4h14v-4" /></svg>
              </button>
            </div>
          </div>
        </div>
      </article>`;
  }).join("");

  grid.hidden = matchingResources.length === 0;
  emptyState.hidden = matchingResources.length !== 0;
  if (matchingResources.length === 0) {
    const emptyTitle = document.querySelector("#empty-title");
    emptyTitle.textContent = activeType === "Saved"
      ? "No saved resources yet"
      : activeType === "Downloaded"
        ? "No downloads for offline study yet"
        : apiCatalogActive && !searchInput.value.trim()
          ? "No reviewed resources are published yet"
          : "No matching resources yet";
  }
  document.querySelector("#load-more-row").hidden = !apiCatalogActive
    || catalogPage >= catalogPages
    || activeType === "Saved"
    || activeType === "Downloaded";
}

function renderCourses() {
  const query = searchInput.value.trim().toLowerCase();
  const matchingCourses = courseCatalog.filter((course) =>
    `${course.title} ${course.topic} ${course.level} ${course.description}`.toLowerCase().includes(query)
  );
  courseGrid.innerHTML = matchingCourses.map((course) => {
    const enrolled = enrolledCourses.has(course.id);
    return `
      <article class="course-card">
        <div class="course-art ${escapeHtml(course.color)}">
          <span class="course-art-shape" aria-hidden="true">${escapeHtml(course.icon)}</span>
          <span class="course-level">${escapeHtml(course.level)}</span>
          <span class="course-art-caption">${escapeHtml(course.topic)}</span>
        </div>
        <div class="course-info">
          <span class="course-topic">${escapeHtml(course.topic)}</span>
          <h3>${escapeHtml(course.title)}</h3>
          <p>${escapeHtml(course.description)}</p>
            <div class="course-footer"><span>${escapeHtml(course.lessonSummary || course.lessons)}</span><button type="button" class="enroll-button${enrolled ? " enrolled" : ""}" data-course-detail="${escapeHtml(course.id)}">${enrolled ? "Continue learning ↗" : "View course ↗"}</button></div>
        </div>
      </article>`;
  }).join("");
  courseGrid.hidden = matchingCourses.length === 0;
  document.querySelector("#course-empty-state").hidden = matchingCourses.length !== 0;
  document.querySelector("#course-load-more-row").hidden = !apiCoursesActive || coursePage >= coursePages;
}

async function openCourseDetails(course) {
  let details = course;
  if (course.serverBacked) {
    const response = await fetch(`/api/v1/courses/${encodeURIComponent(course.slug)}/`, {
      credentials: "same-origin",
      headers: { Accept: "application/json" }
    });
    if (!response.ok) throw new Error(`Course details request failed (${response.status}).`);
    details = await response.json();
  }

  const curriculum = details.lessons || details.curriculum || [];
  activeCourse = {
    ...course,
    ...details,
    id: course.id,
    slug: course.slug,
    curriculum,
    isPaid: Boolean(details.is_paid ?? course.isPaid),
    priceLabel: details.is_paid
      ? `GH₵${details.price_ghs}`
      : (course.priceLabel || "Free")
  };
  document.querySelector("#course-dialog-subject").textContent = `${course.topic} · COURSE DETAILS`;
  document.querySelector("#course-dialog-title").textContent = course.title;
  document.querySelector("#course-dialog-description").textContent = details.description || course.description;
  document.querySelector("#course-dialog-level").textContent = details.level_label || course.level;
  document.querySelector("#course-dialog-instructor").textContent = details.instructor || "Not specified";
  document.querySelector("#course-dialog-count").textContent = String(details.lesson_count ?? curriculum.length);
  document.querySelector("#course-dialog-price").textContent = activeCourse.priceLabel;
  document.querySelector("#course-dialog-curriculum").innerHTML = curriculum.length
    ? curriculum.map((lesson, index) => `
      <article class="course-lesson">
        <span class="course-lesson-number">${index + 1}</span>
        <div>
          <h4>${escapeHtml(lesson.title)}</h4>
          <p>${escapeHtml(lesson.summary || "Lesson overview not provided.")}</p>
        </div>
        <span class="course-lesson-meta">${lesson.duration_minutes ? `${lesson.duration_minutes} min` : ""}${lesson.is_preview ? " · Preview" : ""}</span>
      </article>
    `).join("")
    : "<p class=\"course-payment-note\">The instructor has not added the course curriculum yet.</p>";
  const previewMaterials = [
    ...(details.materials || []),
    ...curriculum.flatMap((lesson) => lesson.materials || [])
  ];
  const previewMaterialsSection = document.querySelector("#course-preview-materials");
  previewMaterialsSection.hidden = previewMaterials.length === 0;
  document.querySelector("#course-dialog-materials").innerHTML = previewMaterials.map((material) => `
    <article class="course-lesson">
      <div>
        <h4>${escapeHtml(material.title)}</h4>
        <p>${escapeHtml(material.description || (material.material_type === "video" ? "Video lesson" : material.material_type === "file" ? "Downloadable resource" : "Additional learning link"))}</p>
      </div>
      <a href="${escapeHtml(material.url)}"${material.material_type === "file" ? "" : ' target="_blank" rel="noopener noreferrer"'}>${material.material_type === "video" ? "Watch ↗" : material.material_type === "file" ? "Download ↗" : "Open ↗"}</a>
    </article>
  `).join("");

  const alreadyEnrolled = enrolledCourses.has(course.id);
  coursePrimaryAction.disabled = alreadyEnrolled && !course.serverBacked;
  coursePrimaryAction.textContent = alreadyEnrolled
    ? "Continue learning"
    : activeCourse.isPaid
      ? `Enrol now · ${activeCourse.priceLabel}`
      : "Enroll for free";
  document.querySelector("#course-payment-note").textContent = alreadyEnrolled
    ? "You are enrolled. Continue to your lessons, resources, and practice test."
    : activeCourse.isPaid
      ? "Continue to secure Paystack checkout to pay this course fee. If you’re signed out, create an account first and you’ll return here afterwards."
      : "Review the course outline before enrolling. You can close this window if it is not right for you.";
  courseDialog.showModal();
}

async function enrollInActiveCourse() {
  if (!activeCourse) return;
  if (enrolledCourses.has(activeCourse.id)) {
    if (activeCourse.serverBacked) {
      window.location.assign(`/courses/${encodeURIComponent(activeCourse.slug)}/learn/`);
    }
    return;
  }
  if (activeCourse.isPaid) {
    const checkoutPath = `/courses/${encodeURIComponent(activeCourse.slug)}/checkout/`;
    const next = encodeURIComponent(checkoutPath);
    window.location.assign(document.body.dataset.authenticated === "true"
      ? checkoutPath
      : `/accounts/register/?next=${next}`);
    return;
  }

  try {
    if (activeCourse.serverBacked) {
      const response = await fetch(`/api/v1/courses/${encodeURIComponent(activeCourse.slug)}/enroll/`, {
        method: "POST",
        credentials: "same-origin",
        headers: { Accept: "application/json", "X-CSRFToken": csrfToken() }
      });
      if (response.status === 401) {
        showToast("Sign in to enrol in this course.");
        return;
      }
      if (response.status === 402) {
        showToast("Online payment is not available for this course yet.");
        return;
      }
      if (!response.ok) throw new Error(`Course enrolment failed (${response.status}).`);
    }

    enrolledCourses.add(activeCourse.id);
    renderCourses();
    courseDialog.close();
    showToast(`You're enrolled in “${activeCourse.title}”`);
  } catch (error) {
    console.error("Course enrolment failed.", error);
    showToast("Course enrolment failed. Please try again.");
  }
}

function setActiveType(type) {
  activeType = type;
  activeCurriculumSubject = "";
  if ((type === "Saved" || type === "Downloaded") && resourceRequestController) {
    resourceRequestController.abort();
    resourceRequestController = null;
  }
  typeButtons.forEach((button) => {
    const selected = button.dataset.type === type;
    button.classList.toggle("selected", selected);
    button.setAttribute("aria-pressed", String(selected));
  });
  renderResources();
  if (apiCatalogActive && type !== "Saved" && type !== "Downloaded") {
    loadServerResources().catch((error) => {
      if (error.name === "AbortError") return;
      console.error("Unable to filter the resource catalogue.", error);
      showToast("The resource filter could not be applied. Please try again.");
    });
  }
}

function findResource(id) {
  return catalog.find((item) => item.id === id)
    || savedResourceCatalog.get(id)
    || offlineResourceCatalog.get(id);
}

function createDownload(resource) {
  const downloadResource = (resource) => {
    if (resource.download_url) {
      const anchor = document.createElement("a");
      anchor.href = resource.download_url;
      anchor.download = `${resource.slug || resource.id}`;
      anchor.target = "_blank";
      anchor.rel = "noopener";
      document.body.append(anchor);
      anchor.click();
      anchor.remove();
    } else {
      const text = [
        resource.title,
        `${resource.subject} · ${resource.level}`,
        "Community Learning Hub — learning resource",
        "",
        resource.description,
        "",
        ...resource.content.flatMap(([heading, body]) => [heading, body, ""])
      ].join("\n");
      const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = `${resource.slug || resource.id}.txt`;
      document.body.append(anchor);
      anchor.click();
      anchor.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    if (!offlineResources.has(resource.id)) {
      offlineResources.add(resource.id);
      offlineResourceCatalog.set(resource.id, resource);
      updateOfflineStatus();
    }
    renderResources();
    showToast(`“${resource.title}” downloaded for offline reading`);
  };

  if (resource.serverBacked && !resource.download_url) {
    fetch(`/api/v1/resources/${encodeURIComponent(resource.slug)}/`, {
      credentials: "same-origin",
      headers: { Accept: "application/json" }
    }).then((response) => {
      if (!response.ok) throw new Error(`Resource detail request failed (${response.status}).`);
      return response.json();
    }).then((detail) => {
      const detailedResource = {
        ...resource,
        content: detail.content
          ? [[resource.type, detail.content]]
          : resource.content,
        download_url: detail.download_url,
        is_pdf: detail.is_pdf,
          read_url: detail.read_url,
        video_url: detail.video_url
      };
      downloadResource(detailedResource);
    }).catch((error) => {
      console.error("Resource download failed.", error);
      showToast("This resource could not be downloaded. Please try again.");
    });
    return;
  }
  downloadResource(resource);
}

async function openResource(resource) {
  if (resource.serverBacked) {
    const response = await fetch(`/api/v1/resources/${encodeURIComponent(resource.slug)}/`, {
      credentials: "same-origin",
      headers: { Accept: "application/json" }
    });
    if (!response.ok) throw new Error(`Resource detail request failed (${response.status}).`);
    const detail = await response.json();
    resource = {
      ...resource,
      content: detail.content
        ? [[resource.type, detail.content]]
        : resource.content,
      download_url: detail.download_url,
      is_pdf: detail.is_pdf,
        read_url: detail.read_url,
      video_url: detail.video_url
    };
  }
  activeResource = resource;
  document.querySelector("#dialog-kicker").textContent = `${resource.type} · ${resource.label}`;
  document.querySelector("#dialog-subject").textContent = `${resource.subject}  ·  ${resource.level}`;
  document.querySelector("#dialog-title").textContent = resource.title;
  document.querySelector("#dialog-description").textContent = resource.description;
  const contentSections = resource.content.map(([heading, paragraph]) =>
    `<section><h3>${escapeHtml(heading)}</h3><p>${escapeHtml(paragraph)}</p></section>`
  ).join("");
  const contentLinks = [
    resource.download_url && !resource.is_pdf ? "<p>Use “Download for offline” to save this approved file to your device.</p>" : "",
    resource.video_url ? `<p><a href="${escapeHtml(resource.video_url)}" target="_blank" rel="noopener noreferrer">Open the video lesson ↗</a></p>` : ""
  ].join("");
  const pdfReader = resource.is_pdf && resource.read_url
    ? `
      <section class="pdf-reader-section">
        <h3>Read this e-book</h3>
        <iframe src="${escapeHtml(resource.read_url)}" title="PDF reader: ${escapeHtml(resource.title)}" loading="lazy"></iframe>
        <p><a href="${escapeHtml(resource.download_url)}" target="_blank" rel="noopener noreferrer">Open PDF in a new tab ↗</a></p>
      </section>
    `
    : "";
  document.querySelector("#dialog-content").innerHTML = `${pdfReader}${contentSections}${contentLinks}`;
  const saveButton = document.querySelector("#dialog-save");
  document.querySelector("#dialog-download").hidden = false;
  saveButton.hidden = false;
  saveButton.textContent = savedResources.has(resource.id) ? "Saved to my library ✓" : "Save to my library";
  dialog.showModal();
}

async function toggleBookmark(resource) {
  const isSaved = savedResources.has(resource.id);
  if (resource.serverBacked) {
    const response = await fetch(`/api/v1/resources/${encodeURIComponent(resource.slug)}/bookmark/`, {
      method: isSaved ? "DELETE" : "POST",
      credentials: "same-origin",
      headers: { Accept: "application/json", "X-CSRFToken": csrfToken() }
    });
    if (response.status === 401) {
      showToast("Sign in to keep resources in your library.");
      return;
    }
    if (!response.ok) throw new Error(`Saving this resource failed (${response.status}).`);
  }

  if (isSaved) {
    savedResources.delete(resource.id);
    savedResourceCatalog.delete(resource.id);
    showToast("Removed from your saved library");
  } else {
    savedResources.add(resource.id);
    if (resource.serverBacked) savedResourceCatalog.set(resource.id, resource);
    showToast("Saved to your library");
  }
  savedCount.textContent = String(savedResources.size);
  renderResources();
  if (dialog.open && activeResource) {
    document.querySelector("#dialog-save").textContent = savedResources.has(activeResource.id)
      ? "Saved to my library ✓"
      : "Save to my library";
  }
}

grid.addEventListener("click", async (event) => {
  const saveButton = event.target.closest("[data-save]");
  const readButton = event.target.closest("[data-read]");
  const downloadButton = event.target.closest("[data-download]");

  try {
    if (saveButton) {
      const resource = findResource(saveButton.dataset.save);
      if (resource) await toggleBookmark(resource);
    } else if (readButton) {
      const resource = findResource(readButton.dataset.read);
      if (resource) await openResource(resource);
    } else if (downloadButton) {
      const resource = findResource(downloadButton.dataset.download);
      if (resource) createDownload(resource);
    }
  } catch (error) {
    console.error("Resource action failed.", error);
    showToast("That resource action failed. Please try again.");
  }
});

courseGrid.addEventListener("click", async (event) => {
  const button = event.target.closest("[data-course-detail]");
  if (!button) return;
  const course = courseCatalog.find((item) => item.id === button.dataset.courseDetail);
  if (!course) return;
  if (course.serverBacked && enrolledCourses.has(course.id)) {
    window.location.assign(`/courses/${encodeURIComponent(course.slug)}/learn/`);
    return;
  }

  try {
    await openCourseDetails(course);
  } catch (error) {
    console.error("Unable to load course details.", error);
    showToast("Course details could not be loaded. Please try again.");
  }
});

coursePrimaryAction.addEventListener("click", enrollInActiveCourse);
document.querySelector("#course-not-now").addEventListener("click", () => courseDialog.close());
document.querySelector("#course-dialog-close").addEventListener("click", () => courseDialog.close());
courseDialog.addEventListener("click", (event) => {
  if (event.target === courseDialog) courseDialog.close();
});

typeButtons.forEach((button) => button.addEventListener("click", () => setActiveType(button.dataset.type)));
curriculumLevel.addEventListener("change", () => {
  updateCurriculumGrades().catch((error) => {
    console.error("Unable to load curriculum grades.", error);
    showToast("Curriculum grades could not be loaded. Please try again.");
  });
});
curriculumGrade.addEventListener("change", () => {
  loadCurriculumGrade(curriculumGrade.value).catch((error) => {
    console.error("Unable to load curriculum subjects.", error);
    showToast("Curriculum subjects could not be loaded. Please try again.");
  });
});
curriculumSubjectGrid.addEventListener("click", async (event) => {
  const standardsButton = event.target.closest("[data-curriculum-indicators]");
  const browseButton = event.target.closest("[data-curriculum-browse]");
  try {
    if (standardsButton) {
      await openCurriculumSubject(standardsButton.dataset.curriculumIndicators);
      return;
    }
    if (!browseButton) return;

    const grade = curriculumFrameworks
      .find((framework) => framework.level === curriculumLevel.value)
      .grades.find((item) => String(item.id) === curriculumGrade.value);
    const subjectId = browseButton.dataset.curriculumBrowse;
    const gradeData = await fetch(`/api/v1/curriculum/grades/${encodeURIComponent(grade.id)}/`, {
      credentials: "same-origin",
      headers: { Accept: "application/json" }
    });
    if (!gradeData.ok) throw new Error(`Curriculum grade request failed (${gradeData.status}).`);
    const subject = (await gradeData.json()).subjects.find((item) => String(item.id) === subjectId);
    if (!subject) throw new Error("The selected curriculum subject is no longer available.");

    const resourceLevels = {
      kg: "Kindergarten",
      primary: "Primary",
      jhs: "JHS",
      shs: "SHS"
    };
    activeCurriculumSubject = subject.catalogue_subject;
    searchInput.value = "";
    levelFilter.value = resourceLevels[curriculumLevel.value];
    activeType = "All";
    typeButtons.forEach((button) => {
      const selected = button.dataset.type === "All";
      button.classList.toggle("selected", selected);
      button.setAttribute("aria-pressed", String(selected));
    });
    renderResources();
    if (apiCatalogActive) await loadServerResources();
    document.querySelector("#library").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    if (error.name === "AbortError") return;
    console.error("Unable to open curriculum resources.", error);
    showToast("Curriculum resources could not be loaded. Please try again.");
  }
});
levelFilter.addEventListener("change", () => {
  activeCurriculumSubject = "";
  renderResources();
  if (apiCatalogActive && activeType !== "Saved" && activeType !== "Downloaded") {
    loadServerResources().catch((error) => {
      if (error.name === "AbortError") return;
      console.error("Unable to filter resources by level.", error);
      showToast("The level filter could not be applied. Please try again.");
    });
  }
});
searchInput.addEventListener("input", () => {
  activeCurriculumSubject = "";
  renderResources();
  renderCourses();
  scheduleServerSearch();
  const query = searchInput.value.trim();
  if (query) {
    document.querySelector("#library").scrollIntoView({ behavior: "smooth", block: "start" });
  }
});

document.querySelector("#reset-library").addEventListener("click", () => {
  searchInput.value = "";
  activeCurriculumSubject = "";
  levelFilter.value = "All";
  setActiveType("All");
  document.querySelector("#library").scrollIntoView({ behavior: "smooth", block: "start" });
});
document.querySelector("#clear-search").addEventListener("click", () => {
  searchInput.value = "";
  activeCurriculumSubject = "";
  levelFilter.value = "All";
  setActiveType("All");
  searchInput.focus();
});
document.querySelector("#dialog-download").addEventListener("click", () => {
  if (activeResource) createDownload(activeResource);
});
document.querySelector("#dialog-save").addEventListener("click", async () => {
  if (!activeResource) return;
  try {
    await toggleBookmark(activeResource);
  } catch (error) {
    console.error("Unable to save this resource.", error);
    showToast("This resource could not be saved. Please try again.");
  }
});
document.querySelector(".dialog-close").addEventListener("click", () => dialog.close());
dialog.addEventListener("click", (event) => {
  if (event.target === dialog) dialog.close();
});

document.querySelectorAll("[data-nav]").forEach((link) => link.addEventListener("click", () => {
  const target = link.dataset.nav;
  document.querySelectorAll("[data-nav]").forEach((item) => item.classList.toggle("active", item.dataset.nav === target));
  const labels = { home: "Overview", library: "E-library", curriculum: "GES / NaCCA curriculum", learning: "Online courses", skills: "Skills training", research: "Research centre", schools: "Schools", offline: "Offline downloads" };
  document.querySelector("#page-title").textContent = labels[target] || "Learning space";
}));

document.querySelectorAll("[data-research]").forEach((button) => button.addEventListener("click", () => {
  const topic = researchTopics[button.dataset.research];
  openResource({ ...topic, type: "Research guide", label: "5 min read", id: button.dataset.research, level: "All levels" });
}));
document.querySelector("[data-research-browse]").addEventListener("click", (event) => {
  event.preventDefault();
  searchInput.value = "research";
  setActiveType("All");
  document.querySelector("#library").scrollIntoView({ behavior: "smooth", block: "start" });
});
document.querySelector("#browse-downloads").addEventListener("click", () => {
  searchInput.value = "";
  levelFilter.value = "All";
  setActiveType("Downloaded");
  document.querySelector("#library").scrollIntoView({ behavior: "smooth", block: "start" });
  if (offlineResources.size === 0) showToast("Choose a resource and tap the download icon to save it for offline reading");
});
document.querySelector("#school-info-link").addEventListener("click", (event) => {
  event.preventDefault();
  showToast("School workspaces are part of the planned platform experience.");
});
document.querySelector("#notification-button").addEventListener("click", () => showToast("You're all caught up."));
document.querySelector("#load-more").addEventListener("click", () => {
  loadServerResources(catalogPage + 1, true).catch((error) => {
    if (error.name === "AbortError") return;
    console.error("Unable to load more resources.", error);
    showToast("More resources could not be loaded. Please try again.");
  });
});
document.querySelector("#load-more-courses").addEventListener("click", () => {
  loadServerCourses(coursePage + 1, true).catch((error) => {
    if (error.name === "AbortError") return;
    console.error("Unable to load more courses.", error);
    showToast("More courses could not be loaded. Please try again.");
  });
});

document.addEventListener("keydown", (event) => {
  if (event.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
    event.preventDefault();
    searchInput.focus();
  }
});

renderResources();
renderCourses();
updateOfflineStatus();
loadBackendData();
