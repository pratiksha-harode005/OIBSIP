const chatArea = document.getElementById("chatArea");
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const speakBtn = document.getElementById("speakBtn");
const statusBadge = document.getElementById("statusBadge");
const reminderBanner = document.getElementById("reminderBanner");
const reminderText = document.getElementById("reminderText");
const dismissReminder = document.getElementById("dismissReminder");

function setStatus(text, busy) {
  statusBadge.textContent = text;
  messageInput.disabled = busy;
  sendBtn.disabled = busy;
  speakBtn.disabled = busy;
}

function appendMessage(sender, text) {
  const row = document.createElement("div");
  row.className = `msg-row ${sender === "You" ? "user" : "assistant"}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const label = document.createElement("strong");
  label.textContent = `${sender}: `;
  bubble.appendChild(label);
  bubble.appendChild(document.createTextNode(text));

  row.appendChild(bubble);
  chatArea.appendChild(row);
  chatArea.scrollTop = chatArea.scrollHeight;
}

function playBrowserBeep() {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(880, ctx.currentTime);
    gain.gain.setValueAtTime(0.2, ctx.currentTime);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.35);
  } catch {
    // Ignore if browser blocks audio before user gesture
  }
}

async function triggerReminder(message) {
  reminderText.textContent = `REMINDER: ${message}`;
  reminderBanner.classList.remove("hidden");
  appendMessage("Assistant", `REMINDER: ${message}`);
  playBrowserBeep();

  try {
    await fetch("/api/alert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
  } catch {
    // Local alert banner already visible
  }
}

async function speakReply(text) {
  setStatus("Speaking...", true);
  try {
    await fetch("/api/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
  } finally {
    setStatus("Ready", false);
    messageInput.focus();
  }
}

async function processUserText(text) {
  setStatus("Thinking...", true);
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();
    appendMessage("Assistant", data.reply);

    if (data.reminder_seconds && data.reminder_message) {
      const delayMs = Math.max(1, data.reminder_seconds) * 1000;
      setTimeout(() => triggerReminder(data.reminder_message), delayMs);
    }

    await speakReply(data.reply);
  } catch (err) {
    appendMessage("Assistant", `Error contacting server: ${err.message}`);
    setStatus("Ready", false);
  }
}

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = messageInput.value.trim();
  if (!text) return;
  messageInput.value = "";
  appendMessage("You", text);
  await processUserText(text);
});

speakBtn.addEventListener("click", async () => {
  setStatus("Listening...", true);
  try {
    const res = await fetch("/api/listen", { method: "POST" });
    const data = await res.json();
    if (!data.success) {
      appendMessage("Assistant", data.text);
      await speakReply(data.text);
      return;
    }
    appendMessage("You", data.text);
    await processUserText(data.text);
  } catch (err) {
    appendMessage("Assistant", `Microphone request failed: ${err.message}`);
    setStatus("Ready", false);
  }
});

dismissReminder.addEventListener("click", () => {
  reminderBanner.classList.add("hidden");
});
