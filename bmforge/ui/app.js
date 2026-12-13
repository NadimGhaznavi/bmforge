"use strict";

const {model, text} = JSON.parse(document.getElementById("model-data").textContent);
const put = (id, value) => { document.getElementById(id).textContent = value; };
const labels = {
  brand: "app.title", "project-label": "project.label", "cases-label": "use_cases.label",
  "read-only": "read_only.label", "view-title": "view.title",
  "view-description": "view.description", draft: "draft.label", "overview-title": "overview.label",
  "actor-label": "actor.label", "goal-label": "goal.label", "precondition-label": "precondition.label",
  "flow-label": "basic_flow.label", "postcondition-label": "postcondition.label", empty: "empty.message"
};
Object.entries(labels).forEach(([id, key]) => put(id, text[key]));
document.title = text["app.title"];
put("project-name", model.title);
put("project-description", model.description);

function selectUseCase(useCase) {
  put("case-id", useCase.id);
  put("case-title", useCase.title);
  put("case-actor", useCase.actor_name);
  put("case-goal", useCase.goal);
  put("case-precondition", useCase.precondition);
  put("case-postcondition", useCase.postcondition);
  const flow = document.getElementById("case-flow");
  flow.replaceChildren(...useCase.basic_flow.map(step => {
    const item = document.createElement("li");
    item.textContent = step;
    return item;
  }));
  document.querySelectorAll(".case-button").forEach(button => {
    button.setAttribute("aria-pressed", String(button.dataset.useCaseId === useCase.id));
  });
}

const list = document.getElementById("use-case-list");
model.use_cases.forEach(useCase => {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "case-button";
  button.dataset.useCaseId = useCase.id;
  const id = document.createElement("span");
  id.textContent = useCase.id;
  button.append(id, document.createTextNode(useCase.title));
  button.addEventListener("click", () => selectUseCase(useCase));
  list.append(button);
});

function quoteLabel(value) {
  return '"' + value.replaceAll("&", "#38;").replaceAll('"', "#quot;")
    .replaceAll("<", "#60;").replaceAll(">", "#62;").replaceAll("\n", " ") + '"';
}

async function drawOverview() {
  const diagram = document.getElementById("diagram");
  try {
    mermaid.initialize({
      startOnLoad: false, securityLevel: "strict", theme: "base", look: "classic", layout: "dagre",
      themeVariables: {
        background: "#111d30", primaryColor: "#142d4d", primaryTextColor: "#f0f5ff",
        primaryBorderColor: "#2997ff", lineColor: "#81c4ff", secondaryColor: "#142d4d",
        tertiaryColor: "#0d1626", fontFamily: "system-ui, sans-serif", fontSize: "16px"
      }
    });
    const actors = new Map();
    model.use_cases.forEach(useCase => {
      if (!actors.has(useCase.actor_id)) {
        actors.set(useCase.actor_id, {id: "a" + actors.size, name: useCase.actor_name});
      }
    });
    const source = ["usecase-beta", "direction LR"];
    actors.forEach(actor => source.push(`actor ${actor.id}(${quoteLabel(actor.name)})`));
    source.push(`systemBoundary project[${quoteLabel(model.title)}]`);
    model.use_cases.forEach((useCase, index) => source.push(`u${index}(${quoteLabel(useCase.title)})`));
    source.push("end");
    model.use_cases.forEach((useCase, index) => {
      source.push(`${actors.get(useCase.actor_id).id} --> u${index}`);
    });
    const {svg} = await mermaid.render("use-case-overview", source.join("\n"));
    diagram.innerHTML = svg;
    diagram.dataset.renderState = "ready";
  } catch (error) {
    diagram.dataset.renderState = "error";
    const message = document.getElementById("diagram-error");
    message.textContent = text["diagram.error"] + " " + error.message;
    message.hidden = false;
    console.error(error);
  }
}

if (model.use_cases.length) {
  selectUseCase(model.use_cases[0]);
  drawOverview();
} else {
  document.getElementById("case-detail").hidden = true;
  document.querySelector(".overview").hidden = true;
  document.getElementById("empty").hidden = false;
  document.getElementById("diagram").dataset.renderState = "empty";
}
