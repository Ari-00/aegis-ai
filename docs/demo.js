const el = id => document.getElementById(id);
const vendor = el("vendor");
const topic = el("topic");
for (const title of Object.keys(reviews)) vendor.add(new Option(title, title));
for (const row of reviews[vendor.value]) topic.add(new Option(row.category, row.category));
topic.value = "Backup recovery";

function quote(id, row) {
  const node = el(id);
  node.replaceChildren();
  if (!row) {
    node.textContent = "No matching clause found.";
    return;
  }
  for (const part of row.text.split(/(\d+ (?:hours|days|years))/g)) {
    if (/^\d/.test(part)) {
      const mark = document.createElement("mark");
      mark.textContent = part;
      node.append(mark);
    } else node.append(part);
  }
}
function render() {
  const row = reviews[vendor.value].find(r => r.category === topic.value);
  el("policy").textContent = "Internal Security Standard §" + row.requirement.section;
  el("contract").textContent = vendor.value + (row.clause ? " §" + row.clause.section : "");
  quote("reference", row.requirement);
  quote("target", row.clause);
  el("status").textContent = row.classification;
  el("reason").textContent = row.reason;
  el("action").textContent = row.remediation;
}
vendor.onchange = topic.onchange = render;
render();
