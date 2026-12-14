document.addEventListener("click", (event) => {
  const quiz = event.target.closest(".quiz-check")?.closest(".quiz");
  if (!quiz) return;

  const answer = quiz.querySelector("input:checked");
  const result = quiz.querySelector(".quiz-result");
  quiz.querySelector(".quiz-correct")?.classList.remove("quiz-correct");
  if (!answer) {
    result.textContent = "Choose an answer first.";
    return;
  }
  if (answer.value !== quiz.dataset.answer) {
    result.textContent = "Try again.";
    return;
  }
  answer.closest("label").classList.add("quiz-correct");
  result.textContent = "✓ Correct.";
  const explanation = document.createElement("span");
  explanation.className = "quiz-explanation";
  explanation.textContent = quiz.dataset.explanation;
  result.append(explanation);
});
