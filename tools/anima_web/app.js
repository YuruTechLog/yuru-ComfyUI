"use strict";

const input = ["source", "glossary", "english", "seed", "features"];
const fields = Object.fromEntries(input.map(id => [id, document.getElementById(id)]));
const translate = document.getElementById("translate");
const enhance = document.getElementById("enhance");
const generate = document.getElementById("generate");
const status = document.getElementById("status");
const draftStatus = document.getElementById("draft-status");
const kitSelectors = ["background", "character-style", "mood"].map(id => document.getElementById(id));
const concept = document.getElementById("concept");
const applyKit = document.getElementById("apply-kit");
const shioakari = "The same original adult anime lighthouse keeper in every image: short asymmetrical copper-orange bob hair, a white crescent-moon hair clip above her left temple, and a short teal cape with a square amber lantern clasp at the collar. Keep her silhouette, hair color, hair clip, cape, and clasp consistent.";
let busy = false;
let restoring = true;
let translatedInput = null;
let revision = 0;
let pendingDraft = null;
let saveTimer;

function queueDraftSave() {
  revision = Math.max(Date.now() * 1000, revision + 1);
  pendingDraft = {
    revision,
    fields: Object.fromEntries(input.map(id => [id, fields[id].value])),
    translatedInput,
  };
  draftStatus.textContent = "下書きを保存中…";
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => saveDraft(), 200);
}

async function saveDraft(keepalive = false) {
  const draft = pendingDraft;
  if (!draft) return;
  try {
    const response = await fetch("/api/draft", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(draft),
      keepalive,
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    if (pendingDraft !== draft) return;
    pendingDraft = null;
    draftStatus.textContent = result.revision === draft.revision
      ? "下書きを保存しました。"
      : "別のタブに新しい下書きがあります。";
  } catch (error) {
    if (pendingDraft === draft) {
      draftStatus.textContent = "下書きを保存できませんでした。 " + error.message;
    }
  }
}

async function restoreDraft() {
  try {
    const response = await fetch("/api/draft");
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    if (!result.draft) {
      draftStatus.textContent = "入力内容はこのPCに自動保存されます。";
      return;
    }
    const draft = result.draft;
    for (const id of input) fields[id].value = draft.fields[id] ?? fields[id].value;
    revision = draft.revision;
    translatedInput = draft.translatedInput;
    draftStatus.textContent = "下書きを復元しました。";
    showStatus(translationIsCurrent() ? "英文を確認してください。" : "原文と用語集を確認して翻訳してください。");
  } catch (error) {
    draftStatus.textContent = "下書きを復元できませんでした。 " + error.message;
  } finally {
    restoring = false;
    updateControls();
  }
}

function translationIsCurrent() {
  return translatedInput?.source === fields.source.value
    && translatedInput?.glossary === fields.glossary.value;
}

function updateControls() {
  const locked = restoring || busy;
  translate.disabled = locked || !fields.source.value.trim();
  const ready = translationIsCurrent() && fields.english.value.trim();
  enhance.disabled = locked || !ready;
  generate.disabled = locked || !ready;
  applyKit.disabled = locked || !ready
    || ![...kitSelectors, fields.features].some(field => field.value.trim());
  concept.disabled = locked;
  for (const select of kitSelectors) select.disabled = locked;
  for (const field of Object.values(fields)) field.disabled = locked;
}

function showStatus(text, error = false) {
  status.textContent = text;
  status.classList.toggle("error", error);
}

async function run(action, body, message, onSuccess) {
  if (busy) return;
  busy = true;
  updateControls();
  showStatus(message);
  try {
    const response = await fetch("/api/" + action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error);
    onSuccess(result);
  } catch (error) {
    showStatus("処理できませんでした。 " + error.message, true);
  } finally {
    busy = false;
    updateControls();
  }
}

for (const field of [fields.source, fields.glossary]) {
  field.addEventListener("input", () => {
    showStatus(translationIsCurrent() ? "英文を確認してください。" : "原文と用語集を確認して翻訳してください。");
    updateControls();
    queueDraftSave();
  });
}
fields.english.addEventListener("input", () => {
  updateControls();
  queueDraftSave();
});
fields.seed.addEventListener("input", queueDraftSave);
fields.features.addEventListener("input", () => {
  updateControls();
  queueDraftSave();
});
for (const select of kitSelectors) select.addEventListener("change", updateControls);

concept.addEventListener("click", () => {
  fields.features.value = shioakari;
  updateControls();
  queueDraftSave();
});

applyKit.addEventListener("click", () => {
  const existing = fields.english.value.trim();
  const extra = [fields.features, ...kitSelectors]
    .map(field => field.value.trim())
    .filter(value => value && !existing.includes(value));
  if (!extra.length) return;
  fields.english.value = [existing, ...extra].join("\n\n");
  queueDraftSave();
  showStatus("描写を追加しました。生成前に英文を確認してください。");
});
window.addEventListener("pagehide", () => {
  clearTimeout(saveTimer);
  saveDraft(true);
});

translate.addEventListener("click", () => {
  const source = fields.source.value;
  const glossary = fields.glossary.value;
  run("translate", { text: source, glossary }, "PLaMo で翻訳中…", result => {
    translatedInput = { source, glossary };
    fields.english.value = result.text;
    queueDraftSave();
    showStatus("翻訳できました。英文を確認・編集できます。");
  });
});

enhance.addEventListener("click", () => {
  run("enhance", { text: fields.english.value }, "Gemma で補足中…", result => {
    fields.english.value = result.text;
    queueDraftSave();
    showStatus("補足できました。画像に渡す英文を確認してください。");
  });
});

generate.addEventListener("click", () => {
  run("generate", { text: fields.english.value, seed: fields.seed.value.trim() }, "Anima-Turbo で生成中…", result => {
    document.getElementById("preview").src = result.url;
    document.getElementById("png").href = result.url;
    document.getElementById("saved").textContent = result.path;
    document.getElementById("result").hidden = false;
    showStatus("PNG を保存しました。");
  });
});

updateControls();
restoreDraft();
