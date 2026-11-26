(function () {
  const reader = document.querySelector("[data-reader]");
  if (!reader) return;

  const sessionId = Number(reader.dataset.sessionId);
  const language = reader.dataset.language || "en";
  const wordsScript = document.getElementById("reader-words");
  const words = wordsScript ? JSON.parse(wordsScript.textContent) : [];
  const wordNodes = Array.from(reader.querySelectorAll("[data-word-index]"));
  const counter = document.querySelector("[data-word-counter]");
  const alignedCounter = document.querySelector("[data-aligned-counter]");
  const ledgerCounter = document.querySelector("[data-ledger-counter]");
  let aligned = 0;
  let mistakes = 0;

  function highlight(item) {
    const node = wordNodes.find((element) => Number(element.dataset.wordIndex) === item.index);
    if (!node) return;
    wordNodes.forEach((element) => element.classList.remove("current"));
    node.classList.add("current");
    const behavior = window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
    node.scrollIntoView({ block: "nearest", behavior });
    if (item.aligned) {
      node.classList.add("aligned");
      node.classList.remove("mispronounced");
      aligned += 1;
    } else {
      node.classList.add("mispronounced");
      node.classList.remove("aligned");
      mistakes += 1;
      const banner = document.querySelector("[data-correction-text]");
      if (banner) banner.textContent = `Almost! Listen: ${item.expected}. Now you try, slowly.`;
    }
    if (counter) counter.textContent = `${item.index + 1} / ${words.length}`;
    if (alignedCounter) alignedCounter.textContent = String(aligned);
    if (ledgerCounter) ledgerCounter.textContent = String(mistakes);
  }

  const audio = new window.KathaaAudio.KathaaAudio({
    sessionId,
    words,
    language,
    onEvent(payload) {
      if (payload.type === "alignment.batch") {
        payload.events.forEach(highlight);
      } else if (payload.type === "session.connected") {
        reader.dataset.status = "connected";
      } else if (payload.type === "error") {
        const banner = document.querySelector("[data-correction-text]");
        if (banner) banner.textContent = payload.message;
      }
    },
  });
  audio.connect();

  document.querySelectorAll("[data-listen]").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        await audio.startMicrophone();
      } catch (error) {
        const banner = document.querySelector("[data-correction-text]");
        if (banner) banner.textContent = error.message;
      }
    });
  });
  document.querySelectorAll("[data-stop-listen]").forEach((button) => {
    button.addEventListener("click", () => audio.stopMicrophone());
  });
  document.querySelectorAll("[data-simulate]").forEach((button) => {
    button.addEventListener("click", () => audio.sendSimulation(Number(button.dataset.simulate)));
  });
  document.querySelectorAll("[data-speak]").forEach((button) => {
    button.addEventListener("click", () => audio.speak(button.dataset.speak, language));
  });
})();
