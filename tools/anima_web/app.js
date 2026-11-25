"use strict";

const input = ["source", "glossary", "english", "seed"];
const fields = Object.fromEntries(input.map(id => [id, document.getElementById(id)]));
const translate = document.getElementById("translate");
const enhance = document.getElementById("enhance");
const generate = document.getElementById("generate");
const status = document.getElementById("status");
let busy = false;
let translatedInput = null;

function translationIsCurrent() {
  return translatedInput?.source === fields.source.value
    && translatedInput?.glossary === fields.glossary.value;
}

function updateControls() {
  translate.disabled = busy || !fields.source.value.trim();
  const ready = translationIsCurrent() && fields.english.value.trim();
  enhance.disabled = busy || !ready;
  generate.disabled = busy || !ready;
  for (const field of Object.values(fields)) field.disabled = busy;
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
  });
}
fields.english.addEventListener("input", updateControls);

translate.addEventListener("click", () => {
  const source = fields.source.value;
  const glossary = fields.glossary.value;
  run("translate", { text: source, glossary }, "PLaMo で翻訳中…", result => {
    translatedInput = { source, glossary };
    fields.english.value = result.text;
    showStatus("翻訳できました。英文を確認・編集できます。");
  });
});

enhance.addEventListener("click", () => {
  run("enhance", { text: fields.english.value }, "Gemma で補足中…", result => {
    fields.english.value = result.text;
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
