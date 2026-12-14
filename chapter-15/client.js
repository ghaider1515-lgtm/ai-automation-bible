const form = document.querySelector("form");
const result = document.querySelector("output");
const submit = document.querySelector("button");
let selected;

form.addEventListener("submit", async event => {
  event.preventDefault();
  submit.disabled = true;
  const text = form.elements.message.value.trim();
  if (selected?.text !== text) selected = { id: crypto.randomUUID(), text };
  try {
    result.textContent = "Submitting…";
    let response = await fetch("/jobs", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Desk": "practice" },
      body: JSON.stringify(selected), signal: AbortSignal.timeout(3000)
    });
    if (!response.ok) throw Error("Submission failed. Check the message and session limit.");
    let job = await response.json();
    for (let i = 0; i < 12; i++) {
      if (job.state === "done") {
        result.textContent = "Suggested queue · " + job.route;
        return;
      }
      if (job.state === "failed") throw Error("The classifier failed. Hold for review.");
      result.textContent = "Job " + job.state + "…";
      await new Promise(resolve => setTimeout(resolve, 250));
      response = await fetch("/jobs/" + job.id, { signal: AbortSignal.timeout(3000) });
      if (!response.ok) throw Error("Could not find this job.");
      job = await response.json();
    }
    throw Error("Still pending. Submit unchanged text to check again.");
  } catch (error) {
    result.textContent = error.message;
  } finally {
    submit.disabled = false;
  }
});
