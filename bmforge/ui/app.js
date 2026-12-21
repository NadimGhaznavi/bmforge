"use strict";

const {model, text, bmumlVersion} = JSON.parse(document.getElementById("model-data").textContent);
const put = (id, value) => { document.getElementById(id).textContent = value; };
const labels = {
  brand: "app.title", "project-label": "project.label", "cases-label": "use_cases.label",
  "read-only": "read_only.label", "view-title": "view.title",
  "view-description": "view.description", draft: "draft.label",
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

const cases = new Map(model.use_cases.map(useCase => [useCase.id, useCase]));
let overview;
const list = document.getElementById("use-case-list");
model.use_cases.forEach(useCase => {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "case-button";
  button.dataset.useCaseId = useCase.id;
  const id = document.createElement("span");
  id.textContent = useCase.id;
  button.append(id, document.createTextNode(useCase.title));
  button.addEventListener("click", () => {
    if (overview) overview.selectModel(useCase.id);
    else selectUseCase(useCase);
  });
  list.append(button);
});

function overviewData() {
  const actors = new Map();
  const useCases = [];
  const relationships = [];
  for (const item of model.use_cases) {
    const actor = "actor:" + item.actor_id;
    const goal = "case:" + item.id;
    actors.set(actor, {id: actor, name: item.actor_name});
    useCases.push({id: goal, modelId: item.id, name: item.title});
    relationships.push({id: "association:" + item.id, type: "association", source: actor, target: goal});
  }
  return {
    type: "use-case", title: text["overview.label"],
    subject: {id: "project", name: model.title},
    actors: [...actors.values()], useCases, relationships
  };
}

function drawOverview() {
  const diagram = document.getElementById("diagram");
  try {
    if (window.bmuml?.version !== bmumlVersion) {
      throw new Error(text["diagram.version"] + " " + bmumlVersion);
    }
    overview = bmuml.render(diagram, overviewData());
    overview.on("select", item => {
      if (item?.type === "use-case") selectUseCase(cases.get(item.modelId));
    });
    overview.selectModel(model.use_cases[0].id);
    diagram.dataset.renderState = "ready";
  } catch (error) {
    diagram.dataset.renderState = "error";
    diagram.hidden = true;
    const message = document.getElementById("diagram-error");
    message.textContent = text["diagram.error"] + " " + error.message;
    message.hidden = false;
    console.error(error);
    selectUseCase(model.use_cases[0]);
  }
}

if (model.use_cases.length) {
  drawOverview();
} else {
  document.getElementById("case-detail").hidden = true;
  document.querySelector(".overview").hidden = true;
  document.getElementById("empty").hidden = false;
  document.getElementById("diagram").dataset.renderState = "empty";
}
