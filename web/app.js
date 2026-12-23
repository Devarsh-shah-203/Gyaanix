"use strict";

const $ = id => document.getElementById(id);
const roles = ["student", "teacher"];
const inputs = ["title", "brand", "question", "answer", "script", "mode", "speed", "limit"];
const fields = ["role", "speech", "caption", "kind", "board"];
let avatars = ["mira", "dev"];
let clips = {}, scenes = [], selected = 0;
let dirty = false, editing = false, busy = false, hasAI = false;
let revision = 0, recording = null, timer, paintId = 0;

function message(text, error = false) {
  $("status").textContent = text;
  $("status").classList.toggle("error", error);
}

function action(fn) {
  return async event => {
    try { await fn(event); }
    catch (e) { message(e.message, true); }
  };
}

function click(id, fn) {
  $(id).onclick = action(fn);
}

function lock(value) {
  busy = value;
  for (const el of document.querySelectorAll("button,input,select,textarea")) el.disabled = value;
  if (!value) audioMode();
}

async function api(path, body) {
  const options = body ? {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(body)
  } : {};
  const response = await fetch(path, options);
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.error || "Studio connection failed. Check the console window.");
  }
  return response;
}

function replaceUrl(el, key, blob) {
  if (el[key]?.startsWith("blob:")) URL.revokeObjectURL(el[key]);
  if (blob) el[key] = URL.createObjectURL(blob);
  else el.removeAttribute(key);
}

function project(includeAudio = true) {
  const data = Object.fromEntries(inputs.map(key => [key, $(key).value]));
  data.cast = {};
  roles.forEach((r, i) => {
    data.cast[r] = {avatar: avatars[i], voice: $(r + "Voice").value};
  });
  if (includeAudio) data.recordings = clips;
  return {...data, version: 1};
}

function audioMode() {
  const mode = $("mode").value;
  $("explain").textContent = {
    silent: "Uploaded clips still play. Other scenes use estimated timing without narration.",
    sample: "The six bundled recordings match the Goodwill dialogue. Voice choices apply only to Kokoro.",
    recordings: "In Scenes, attach a recording to every turn. Use a WAV, MP3 or your microphone.",
    kokoro: hasAI ? "Kokoro reads each line locally. Attached recordings take priority." :
      "Run Setup-Voices.cmd and restart Studio to use Kokoro."
  }[mode];
  for (const id of ["speed", "teacherVoice", "studentVoice"]) $(id).disabled = mode !== "kokoro" || busy;
}

function showCast() {
  roles.forEach((role, i) => {
    $(role+"Face").src = "/" + avatars[i] + ".png";
    $(role+"Name").textContent = avatars[i] === "dev" ? "Dev" : "Mira";
  });
  audioMode();
}

function panel(id) {
  for (const tab of ["lesson", "cast", "turns"]) {
    $(tab).hidden = id !== tab;
    $(tab+"Tab").classList.toggle("active", id === tab);
  }
}

function stillMode() {
  $("movie").pause();
  $("movie").hidden = true;
  $("still").hidden = !$("still").getAttribute("src");
  $("placeholder").hidden = !$("still").hidden;
}

function invalidate() {
  revision++;
  dirty = true;
  $("download").hidden = true;
  $("duration").textContent = "Preview pending";
  $("audio").pause();
  $("audio").hidden = true;
  replaceUrl($("movie"), "src", null);
  stillMode();
}

function checkEdits() {
  if (editing) throw new Error("Apply or discard your scene edits first.");
}

function captionHint() {
  $("boardHelp").textContent = $("kind").value === "table" ?
    "Use ~ between cells and ; between rows. Include a header and 1–5 rows." :
    "Use a spaced slash ( / ) to reveal steps. Unspaced fractions like 1/5 stay intact.";
}

function showFields() {
  const scene = scenes[selected];
  $("fields").hidden = !scene;
  if (!scene) return;
  editing = false;
  for (const key of fields) $(key).value = scene[key];
  $("audioInfo").textContent = clips[selected] ?
    "Your recording replaces this line." : "Uses the selected audio source. To override it, add a short clip.";
  $("remove").hidden = !clips[selected];
  $("audio").pause();
  $("audio").hidden = true;
  captionHint();
  [...$("turnList").children].forEach((button, i) => button.classList.toggle("active", i === selected));
}

async function still() {
  const id = ++paintId;
  const version = revision;
  const response = await api("/api/still", {...project(false), index: selected});
  const blob = await response.blob();
  if (id !== paintId || version !== revision || busy) return;
  replaceUrl($("still"), "src", blob);
  stillMode();
}

async function plan() {
  const version = revision;
  const next = await (await api("/api/plan", project(false))).json();
  if (version !== revision) return;
  scenes = next;
  selected = Math.min(selected, scenes.length - 1);
  $("count").textContent = scenes.length + " scenes";
  $("turnList").replaceChildren();
  scenes.forEach((scene, i) => {
    const button = document.createElement("button");
    button.textContent = String(i+1).padStart(2, "0") + " · " + scene.role;
    button.onclick = action(async () => {
      checkEdits();
      selected = i;
      showFields();
      await still();
    });
    $("turnList").append(button);
  });
  showFields();
  await still();
}

function load(data, example) {
  clearTimeout(timer);
  if (!data || typeof data.script !== "string" || data.version && data.version !== 1) {
    throw new Error("Choose a Gyaanix v1 JSON project.");
  }
  if (data.script.length > 14000) throw new Error("Script too long.");
  const cast = data.cast || {};
  avatars = [cast.student?.avatar || "mira", cast.teacher?.avatar || "dev"];
  if (avatars.slice().sort().join() !== "dev,mira") throw new Error("Unknown avatar pair.");
  clips = data.recordings || {};
  selected = 0;
  editing = false;
  for (const k of inputs) $(k).value = data[k] ?? "";
  $("speed").value = data.speed || 1;
  $("limit").value = data.limit ?? 180;
  $("studentVoice").value = cast.student?.voice || "hf_alpha";
  $("teacherVoice").value = cast.teacher?.voice || "hm_omega";
  $("example").value = example;
  $("example").dataset.previous = example;
  panel("lesson");
  showCast();
  replaceUrl($("still"), "src", null);
  invalidate();
  dirty = false;
  message(data.mode === "sample" ? "Select Build preview to hear the two included voices." :
    "Select Cast & voice to set narration, or keep captions only.");
  if (data.question && data.answer) return plan();
}

async function example(name) {
  if (name === "blank") return load({brand:"Sanskruti Coaching", script:"", mode:hasAI?"kokoro":"silent"}, name);
  return load(await (await api("/examples/"+name)).json(), name);
}

function newAudioMode() {
  if ($("mode").value === "sample") {
    $("mode").value = hasAI ? "kokoro" : "silent";
    message("Script changed. Check the new audio source in Cast & voice.");
    audioMode();
  }
}

function update() {
  invalidate();
  message("Changes saved in this tab. Rebuild the preview to check them.");
  audioMode();
}

$("script").onbeforeinput = event => {
  if (Object.keys(clips).length && !confirm("Rewriting the full script detaches custom audio. Continue? Edit one turn in Scenes to keep other clips.")) {
    event.preventDefault();
  }
};

for (const id of [...inputs,"studentVoice","teacherVoice"]) {
  $(id).oninput = () => {
    update();
    if (id === "script") {
      newAudioMode();
      if (Object.keys(clips).length) {
        clips = {};
        message("Rewriting dialogue detaches recordings. Use Scenes to keep clips on other turns.", true);
      }
    }
    clearTimeout(timer);
    timer = setTimeout(action(async () => {
      if (!busy && !editing && !$("lesson").hidden) await plan();
    }), 500);
  };
}

for (const id of fields) $(id).oninput = () => {
  editing = true;
  captionHint();
  message("Apply this scene to update the script.");
};

click("apply", async () => {
  const row = Object.fromEntries(fields.map(key => [key, $(key).value.trim()]));
  if (!row.speech || !row.caption || !row.board || fields.some(k => /[|\r\n]/.test(row[k]))) {
    throw new Error("Fill each field on one line without vertical bars.");
  }
  const old = scenes[selected];
  const turns = scenes.map((s, i) => i === selected ? row : s);
  const script = turns.map(s => s.role + ": " + [s.speech,s.caption,s.kind,s.board].join(" | ")).join("\n");
  if (script.length > 14000) throw new Error("Use a shorter script to save all board text.");
  await api("/api/plan", {...project(false), script});
  if (old.speech !== row.speech || old.role !== row.role) {
    if (clips[selected] && !confirm("Detach this recording after changing the speech?")) return;
    delete clips[selected];
    newAudioMode();
  }
  $("script").value = script;
  editing = false;
  invalidate();
  await plan();
  message("Updated the script. The reviewed board text is now explicit on every line.");
});
click("undo", showFields);
click("swap", () => { avatars.reverse(); showCast(); update(); });
click("lessonTab", () => { checkEdits(); panel("lesson"); });
for (const id of ["castTab","toCast"]) click(id, () => { checkEdits(); panel("cast"); });
for (const id of ["turnsTab","toTurns"]) click(id, async () => {
  checkEdits();
  clearTimeout(timer);
  await plan();
  panel("turns");
});
click("refresh", async () => { checkEdits(); await plan(); });
click("prompt", async () => {
  const template = await (await api("/prompt")).text();
  const text = template + "\nTopic: " + $("title").value + "\nQuestion: " + $("question").value +
    "\nCorrect answer: " + $("answer").value + "\nTarget seconds: " + ($("limit").value || 180);
  await navigator.clipboard.writeText(text);
  message("Prompt copied. Paste it into ChatGPT, review the reply and paste the dialogue back here.");
});

function canReplace() {
  return !(editing || dirty) || confirm("Replace this lesson? Save a project first to keep your edits.");
}

$("example").onchange = action(async () => {
  if (!canReplace()) { $("example").value = $("example").dataset.previous; return; }
  await example($("example").value);
});
click("open", () => { if (canReplace()) $("project").click(); });
$("project").onchange = action(async () => {
  const f = $("project").files[0];
  $("project").value = "";
  if (!f) return;
  if (f.size > 64*1024*1024) throw new Error("Project exceeds 64 MB.");
  await load(JSON.parse(await f.text()), "");
});
click("save", () => {
  checkEdits();
  const link = document.createElement("a");
  link.download = "Gyaanix-project.json";
  const blob = new Blob([JSON.stringify(project(), null, 2)], {type:"application/json"});
  if (blob.size > 64*1024*1024) throw new Error("Use shorter or compressed clips. Project exceeds 64 MB.");
  link.href = URL.createObjectURL(blob);
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  dirty = false;
  message("Project downloaded. Reopen its JSON to continue editing.");
});

function playClip(blob) {
  replaceUrl($("audio"), "src", blob);
  $("audio").hidden = false;
  $("audio").play().catch(() => message("Click play on the audio controls."));
}

function attach(blob, index) {
  if (!blob.size || blob.size > 12e6) throw new Error("Choose a nonempty recording below 12 MB.");
  const reader = new FileReader();
  reader.onload = action(() => {
    const encoded = reader.result.split(",")[1];
    const next = {...clips, [index]: encoded};
    if (JSON.stringify(next).length > 65e6) throw new Error("Use shorter or compressed clips for this project.");
    clips = next;
    update();
    showFields();
    playClip(blob);
  });
  reader.readAsDataURL(blob);
}

click("attach", () => { checkEdits(); $("clip").click(); });
$("clip").onchange = action(() => {
  const f = $("clip").files[0];
  $("clip").value = "";
  if (f) attach(f, selected);
});
click("remove", () => {
  checkEdits();
  if (confirm("Remove this turn’s audio override?")) { delete clips[selected]; update(); showFields(); }
});
click("record", async () => {
  if (recording) { recording.stop(); return; }
  checkEdits();
  $("audio").pause();
  $("movie").pause();
  const mic = await navigator.mediaDevices.getUserMedia({audio:true});
  const chunks = [];
  try {
    recording = new MediaRecorder(mic);
    const index = selected;
    const stopTimer = setTimeout(() => { if (recording?.state === "recording") recording.stop(); }, 59000);
    recording.ondataavailable = e => chunks.push(e.data);
    recording.onstop = action(() => {
      clearTimeout(stopTimer);
      const blob = new Blob(chunks, {type:recording.mimeType});
      mic.getTracks().forEach(t => t.stop());
      recording = null;
      lock(false);
      $("record").textContent = "Record mic";
      attach(blob, index);
    });
    recording.start();
    lock(true);
    $("record").disabled = false;
    $("record").textContent = "Stop mic";
    message("Recording this turn. Click Stop mic to finish.");
  } catch (e) {
    mic.getTracks().forEach(t => t.stop());
    recording = null;
    throw e;
  }
});
click("listen", async () => {
  checkEdits();
  if (clips[selected]) {
    const buf = Uint8Array.from(atob(clips[selected]), c => c.charCodeAt(0));
    playClip(new Blob([buf]));
    return;
  }
  if (!["sample","kokoro"].includes($("mode").value)) throw new Error("Choose Kokoro or attach a recording first.");
  lock(true);
  try {
    message("Preparing this voice…");
    playClip(await (await api("/api/audition", {...project(false), index:selected})).blob());
    message("Listen to the pronunciation and check the numbers.");
  } finally { lock(false); }
});

async function render(full) {
  checkEdits();
  clearTimeout(timer);
  paintId++;
  lock(true);
  $("progress").hidden = false;
  $("progress").value = 0;
  $("movie").pause();
  $("audio").pause();
  message("Preparing your lesson…");
  try {
    const job = await (await api("/api/render", {...project(), full})).json();
    while (true) {
      const state = await (await api("/status/" + job.id)).json();
      if (state.state === "error") throw new Error(state.message);
      if (state.state === "ready") {
        const video = await (await api("/media/" + job.id)).blob();
        replaceUrl($("movie"), "src", video);
        $("still").hidden = $("placeholder").hidden = true;
        $("movie").hidden = $("download").hidden = false;
        $("download").href = $("movie").src;
        $("download").download = full ? "Gyaanix-1080p.mp4" : "Gyaanix-preview.mp4";
        $("download").textContent = full ? "Download 1080p MP4 ↓" : "Download preview MP4 ↓";
        $("duration").textContent = state.duration + "s · " + (full ? "1080p" : "540p");
        const over = +$("limit").value > 0 && state.duration > +$("limit").value;
        message(over ? "Over target. Shorten your lesson or change the limit in Cast & voice." :
          "Ready. Press play to review the video and check your answer.", over);
        break;
      }
      message(state.message);
      $("progress").value = state.progress;
      await new Promise(resolve => setTimeout(resolve, 500));
    }
  } finally {
    $("progress").hidden = true;
    lock(false);
  }
}
click("preview", () => render(false));
click("render", () => render(true));
window.onbeforeunload = e => {
  if (dirty || editing || busy) { e.preventDefault(); e.returnValue = ""; }
};

action(async () => {
  for (const role of roles) {
    for (const name of ["hf_alpha","hf_beta","hm_omega","hm_psi"]) {
      $(role+"Voice").add(new Option(name,name));
    }
  }
  hasAI = (await (await api("/api/config")).json()).voices;
  await example("goodwill");
})();
