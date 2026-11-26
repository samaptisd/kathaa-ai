window.KathaaAudio = (function () {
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
      if (!window.speechSynthesis) return;
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = language === "bn" ? "bn-IN" : language === "hi" ? "hi-IN" : "en-IN";
      utterance.rate = 0.9;
      window.speechSynthesis.speak(utterance);
    }
  }

  return { KathaaAudio };
})();
