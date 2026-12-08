(() => {
  const toast = document.querySelector(".copy-toast");
  let toastTimer;

  async function writeClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }
    const field = document.createElement("textarea");
    field.value = text;
    field.setAttribute("readonly", "");
    field.style.position = "fixed";
    field.style.opacity = "0";
    document.body.appendChild(field);
    field.select();
    document.execCommand("copy");
    field.remove();
  }

  document.addEventListener("click", async (event) => {
    const contentButton = event.target.closest("[data-copy-content]");
    if (contentButton) {
      const content = document.getElementById(contentButton.dataset.copyContent);
      if (!content) return;
      try {
        await writeClipboard(content.innerText.trim());
        toast.textContent = "এই পেজের লেখা কপি হয়েছে।";
      } catch {
        toast.textContent = "কপি করা যায়নি। লেখা নির্বাচন করে কপি করুন।";
      }
      toast.classList.add("is-visible");
      window.clearTimeout(toastTimer);
      toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 2400);
      return;
    }

    const button = event.target.closest("[data-copy-question]");
    if (!button) return;
    const card = document.getElementById(`question-${button.dataset.copyQuestion}`);
    if (!card) return;

    const prompt = card.querySelector(".question-prompt")?.innerText.trim() || "";
    const category = card.querySelector(".topic-tag")?.innerText.trim() || "";
    const source = card.querySelector(".source-tag")?.innerText.trim() || "";
    const options = [...card.querySelectorAll(".option-button")].map((option) => {
      const letter = option.querySelector(".option-letter")?.innerText.trim() || "";
      const text = option.querySelector(".option-text")?.innerText.trim() || "";
      return `${letter}. ${text}`;
    });
    const text = [prompt, ...options, [category, source].filter(Boolean).join(" · ")]
      .filter(Boolean)
      .join("\n");

    try {
      await writeClipboard(text);
      toast.textContent = "প্রশ্ন ও অপশন কপি হয়েছে।";
      toast.classList.add("is-visible");
      window.clearTimeout(toastTimer);
      toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 2200);
    } catch {
      toast.textContent = "কপি করা যায়নি। লেখা নির্বাচন করে কপি করুন।";
      toast.classList.add("is-visible");
      window.clearTimeout(toastTimer);
      toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 2600);
    }
  });
})();
