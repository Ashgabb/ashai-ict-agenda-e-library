(() => {
  const page = document.querySelector(".learning-page");
  if (!page) return;

  const courseSlug = encodeURIComponent(page.dataset.courseSlug);
  const csrfToken = document.querySelector("#csrf-form input[name=csrfmiddlewaretoken]").value;
  const generateButton = document.querySelector("#generate-quiz");
  const quizForm = document.querySelector("#quiz-form");
  const quizQuestions = document.querySelector("#quiz-questions");
  const quizStatus = document.querySelector("#quiz-status");
  const quizResults = document.querySelector("#quiz-results");
  let activeQuiz = null;

  function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, (character) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;"
    })[character]);
  }

  async function responseJson(response) {
    const data = await response.json();
    if (!response.ok) {
      const error = new Error(data.message || data.error || `Request failed (${response.status}).`);
      error.status = response.status;
      throw error;
    }
    return data;
  }

  function renderQuiz(quiz) {
    activeQuiz = quiz;
    quizResults.innerHTML = "";
    quizQuestions.innerHTML = quiz.questions.map((question, index) => `
      <fieldset class="quiz-question">
        <legend>${index + 1}. ${escapeHtml(question.question)}</legend>
        ${Object.entries(question.choices).map(([key, choice]) => `
          <label class="quiz-choice">
            <input type="radio" name="${escapeHtml(question.id)}" value="${escapeHtml(key)}" required />
            <span><strong>${escapeHtml(key)}.</strong> ${escapeHtml(choice)}</span>
          </label>
        `).join("")}
      </fieldset>
    `).join("");
    quizForm.hidden = false;
    quizStatus.textContent = "Choose one answer for every question, then submit.";
    generateButton.hidden = true;
  }

  generateButton.addEventListener("click", async () => {
    generateButton.disabled = true;
    quizStatus.textContent = "Preparing your practice test…";
    try {
      const response = await fetch(`/api/v1/courses/${courseSlug}/quiz/`, {
        method: "POST",
        credentials: "same-origin",
        headers: { Accept: "application/json", "X-CSRFToken": csrfToken }
      });
      renderQuiz(await responseJson(response));
    } catch (error) {
      console.error("Quiz generation failed.", error);
      quizStatus.textContent = error.status === 503
        ? "AI quiz generation is not configured yet. Please try again later."
        : error.status === 400
          ? "Add lesson text to this course before generating a practice test."
          : "The practice test could not be generated. Please try again later.";
      generateButton.disabled = false;
    }
  });

  quizForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!activeQuiz) return;
    const answers = Object.fromEntries(
      activeQuiz.questions.map((question) => [
        question.id,
        new FormData(quizForm).get(question.id)
      ])
    );
    const submitButton = quizForm.querySelector("button[type=submit]");
    submitButton.disabled = true;
    quizStatus.textContent = "Checking your answers…";
    try {
      const response = await fetch(`/api/v1/courses/${courseSlug}/quiz/submit/`, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken
        },
        body: JSON.stringify({ answers })
      });
      const result = await responseJson(response);
      quizResults.innerHTML = `
        <h3>Your result: ${result.score} / ${result.total}</h3>
        ${result.questions.map((question, index) => `
          <p><strong>Question ${index + 1}: ${escapeHtml(question.correct_answer)}</strong> — ${escapeHtml(question.explanation)}</p>
        `).join("")}
      `;
      quizStatus.textContent = "Your attempt has been saved.";
      quizForm.hidden = true;
    } catch (error) {
      console.error("Quiz submission failed.", error);
      quizStatus.textContent = "Your answers could not be submitted. Please try again.";
      submitButton.disabled = false;
    }
  });

  document.querySelectorAll("[data-complete-lesson]").forEach((button) => {
    button.addEventListener("click", async () => {
      button.disabled = true;
      try {
        const response = await fetch(
          `/api/v1/courses/${courseSlug}/lessons/${encodeURIComponent(button.dataset.completeLesson)}/complete/`,
          {
            method: "POST",
            credentials: "same-origin",
            headers: { Accept: "application/json", "X-CSRFToken": csrfToken }
          }
        );
        await responseJson(response);
        button.textContent = "Completed ✓";
      } catch (error) {
        console.error("Lesson completion failed.", error);
        button.disabled = false;
        button.textContent = "Could not save. Try again";
      }
    });
  });
})();
