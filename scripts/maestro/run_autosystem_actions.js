/* global console, http, env */
/* eslint-disable no-var */
/* eslint-disable no-undef */

function getVar(name, fallback) {
  try {
    if (typeof env !== "undefined" && typeof env[name] !== "undefined") {
      var ev = env[name];
      if (ev !== null && String(ev).trim() !== "") return String(ev);
    }
  } catch (e0) {
    // ignore
  }

  try {
    if (typeof globalThis !== "undefined" && typeof globalThis[name] !== "undefined") {
      var v = globalThis[name];
      if (v !== null && String(v).trim() !== "") return String(v);
    }
  } catch (e) {
    // ignore
  }
  return fallback;
}

function isTrue(value) {
  return /^(1|true|yes|y|on)$/i.test(String(value || "").trim());
}

function splitActions(value) {
  return String(value)
    .trim()
    .split(/\s+/)
    .filter(function (x) {
      return x && x.length > 0;
    });
}

var restart = isTrue(getVar("SQL_RESTART_SERVICE", ""));
var actionsValue = getVar("ACTIONS", "");
var actions = [];

if (actionsValue) {
  actions = splitActions(actionsValue);
}

if (!restart && actions.length === 0) {
  throw new Error("Variavel ACTIONS nao definida. Ex: ACTIONS=\"NaoSolicitaLoginSmart\"");
}

var host = getVar("SQL_BRIDGE_HOST", "127.0.0.1");
var port = getVar("SQL_BRIDGE_PORT", "5055");
var url = "http://" + host + ":" + port + "/run";

var payload = { actions: actions };

if (restart) {
  payload.restart = true;
  payload.process_name = getVar("SERVICE_PROCESS_NAME", "");
  payload.start_cmd = getVar("SERVICE_START_CMD", "");
  payload.start_cwd = getVar("SERVICE_START_CWD", "");
  payload.start_wait_ms = parseInt(getVar("SERVICE_START_WAIT_MS", "0"), 10) || 0;
  var waitPort = getVar("SERVICE_START_WAIT_PORT", "");
  if (waitPort) payload.wait_port = parseInt(waitPort, 10) || 0;
  var waitHost = getVar("SERVICE_START_WAIT_HOST", "");
  if (waitHost) payload.wait_host = waitHost;
}

var response = http.post(url, {
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(payload)
});

if (!response.ok) {
  throw new Error("SQL bridge erro: HTTP " + response.status + " - " + response.body);
}

var data;
try {
  data = JSON.parse(response.body);
} catch (e) {
  throw new Error("Falha ao interpretar resposta do SQL bridge: " + response.body);
}

if (!data || data.ok !== true) {
  throw new Error("SQL bridge retorno invalido: " + response.body);
}
