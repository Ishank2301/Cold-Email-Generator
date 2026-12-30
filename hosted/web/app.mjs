async function post(path, values) {
  const res = await fetch('/api/' + path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(values)});
  if (!res.ok) {
    const detail = (await res.json().catch(() => ({}))).detail;
    throw new Error(typeof detail === 'string' ? detail : 'Service unavailable. Please retry.');
  }
  return res.json();
}
const el = id => document.getElementById(id);
const form = document.querySelector("form");
const subject = el("subject"), message = el("message"), status = el("status"), note = el("copyStatus");
const clear = () => { subject.value = message.value = status.textContent = note.textContent = ""; };
form.onreset = clear;
form.oninput = () => {
  status.textContent = message.value ? "Select Draft email again to apply your changes." : "";
};

form.onsubmit = async event => {
  event.preventDefault();
  try {
    const values = Object.fromEntries(["company","role","brief","sender","projects"].map(key=>[key,el(key).value.trim()]));
    const result = await post("draft",values);
    subject.value = result.subject;
    message.value = result.message;
    note.textContent = "";
    status.textContent = result.matches.length ? "Matched skills · " + result.matches.join(", ") : "No shared skills found. Project references omitted.";
    if (innerWidth<761) document.querySelector("section").scrollIntoView({block:"start"});
  } catch (error) { status.textContent = error.message; }
};
function output() {
  if (!message.value.trim() || !subject.value.trim()) {
    note.textContent = "Add a subject and message first.";
    return "";
  }
  return "Subject: " + subject.value.trim() + "\n\n" + message.value.trim();
}
el("copy").onclick = async () => {
  const text = output();
  if (!text) return;
  try {
    await navigator.clipboard.writeText(text);
    note.textContent = "Subject and message copied.";
  } catch {
    note.textContent = "Clipboard unavailable. Select the text manually or download a TXT file.";
  }
};
el("save").onclick = () => {
  const text = output();
  if (!text) return;
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([text],{type:"text/plain;charset=utf-8"}));
  link.download = "introduction.txt";
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
