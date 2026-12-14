const form = document.querySelector("form");
const output = document.querySelector("output");
const button = document.querySelector("button");

// book-start classify
async function suggest(text) {
  const body = JSON.stringify({ text });
  for (let attempt = 0; attempt < 2; attempt++) {
    const reply = await fetch("/classify", {
      method: "POST", body, signal: AbortSignal.timeout(3000),
      headers: { "Content-Type": "application/json" }
    });
    if (reply.status === 502 && attempt === 0) {
      output.textContent = "Starting the practice model…";
      await new Promise(resolve => setTimeout(resolve, 700));
      continue;
    }
    if (!reply.ok) throw Error("Hold for review");
    const result = await reply.json();
    const labels = ["invoice", "dispatch", "estimate", "review"];
    if (!labels.includes(result.suggestion)
        || result.review_required !== true) {
      throw Error("Invalid result");
    }
    return result.suggestion;
  }
}
// book-end classify

form.addEventListener("submit", async event => {
  event.preventDefault();
  button.disabled = true;
  const note = form.elements.note;
  note.readOnly = true;
  output.textContent = "Checking…";
  try {
    const label = await suggest(note.value);
    output.textContent = "Suggested tray · " + label + " · Check before filing";
  } catch {
    output.textContent = "No result. Hold for review.";
  } finally {
    button.disabled = false;
    note.readOnly = false;
  }
});
