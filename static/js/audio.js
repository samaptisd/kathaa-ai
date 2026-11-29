window.KathaaAudio = (function () {
  const LANGUAGE_TAGS = {
    bn: ["bn-IN", "bn-BD", "bn"],
    hi: ["hi-IN", "hi"],
    en: ["en-IN", "en-US", "en-GB", "en"],
  };

  function languageTags(language) {
    const code = String(language || "en").split("-")[0];
    return LANGUAGE_TAGS[code] || [language || "en"];
  }

  function pickVoice(language) {
    const voices = window.speechSynthesis ? window.speechSynthesis.getVoices() : [];
    for (const tag of languageTags(language)) {
      const exact = voices.find((voice) => voice.lang.toLowerCase() === tag.toLowerCase());
      if (exact) return exact;
      const prefix = tag.toLowerCase().split("-")[0];
      const partial = voices.find((voice) => voice.lang.toLowerCase().startsWith(prefix));
      if (partial) return partial;
    }
    return null;
  }

  function speak(text, language) {
    if (!text || !window.speechSynthesis || typeof window.SpeechSynthesisUtterance === "undefined") return false;
    window.speechSynthesis.cancel();
    const utterance = new window.SpeechSynthesisUtterance(text);
    utterance.lang = languageTags(language)[0];
    utterance.rate = 0.9;
    const voice = pickVoice(language);
    if (voice) utterance.voice = voice;
    window.setTimeout(() => {
      window.speechSynthesis.resume();
      window.speechSynthesis.speak(utterance);
    }, 50);
    return true;
  }

  function buttonLanguage(button) {
    const scope = button.closest("[data-language]");
    return button.dataset.language || (scope && scope.dataset.language) || document.documentElement.lang || "en";
  }

  function bindSpeakButtons() {
    document.querySelectorAll("[data-speak]").forEach((button) => {
      if (button.dataset.speakBound === "true") return;
      button.dataset.speakBound = "true";
      button.addEventListener("click", () => speak(button.dataset.speak, buttonLanguage(button)));
    });
  }

  if (window.speechSynthesis && typeof window.speechSynthesis.addEventListener === "function") {
    window.speechSynthesis.addEventListener("voiceschanged", () => window.speechSynthesis.getVoices());
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bindSpeakButtons);
  } else {
    bindSpeakButtons();
  }

  function toBase64(buffer) {
    const bytes = new Uint8Array(buffer);
    let binary = "";
    for (let i = 0; i < bytes.byteLength; i += 1) binary += String.fromCharCode(bytes[i]);
    return btoa(binary);
  }

  class KathaaAudio {
    constructor(options) {
      this.sessionId = options.sessionId;
      this.words = options.words || [];
      this.language = options.language || "en";
      this.onEvent = options.onEvent || function () {};
      this.socket = null;
      this.recorder = null;
      this.stream = null;
    }

    connect() {
      const protocol = window.location.protocol === "https:" ? "wss" : "ws";
      const url = `${protocol}://${window.location.host}/ws/session/${this.sessionId}/`;
      this.socket = new WebSocket(url);
      this.socket.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          this.onEvent(payload);
        } catch (error) {
          console.error("Invalid socket message", error);
        }
      };
      this.socket.onclose = () => this.onEvent({ type: "session.closed" });
      return this.socket;
    }

    async startMicrophone() {
      if (!navigator.mediaDevices || !window.MediaRecorder) {
        this.onEvent({ type: "error", message: "Microphone is not available in this browser." });
        return false;
      }
      this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      this.recorder = new MediaRecorder(this.stream);
      this.recorder.ondataavailable = async (event) => {
        if (!this.socket || this.socket.readyState !== 1 || event.data.size === 0) return;
        const buffer = await event.data.arrayBuffer();
        this.socket.send(JSON.stringify({
          type: "audio.chunk",
          audio: toBase64(buffer),
          words: this.words,
          language: this.language,
          attempt_no: 1,
        }));
      };
      this.recorder.start(900);
      this.onEvent({ type: "mic.started" });
      return true;
    }

    stopMicrophone() {
      if (this.recorder && this.recorder.state !== "inactive") this.recorder.stop();
      if (this.stream) this.stream.getTracks().forEach((track) => track.stop());
      this.onEvent({ type: "mic.stopped" });
    }

    sendSimulation(attemptNo) {
      if (!this.socket || this.socket.readyState !== 1) return;
      this.socket.send(JSON.stringify({
        type: "audio.chunk",
        audio: "",
        words: this.words,
        language: this.language,
        attempt_no: attemptNo || 1,
      }));
    }

    speak(text, language) {
      return speak(text, language);
    }
  }

  return { KathaaAudio, speak, bindSpeakButtons };
})();
