import { api } from "./api.js";

let role = "PUBLIC";
const listeners = new Set();
let sessionRequest = null;

export function getOperatorRole() {
  return role;
}

export function onOperatorRoleChange(listener, isActive = () => true) {
  const subscription = { listener, isActive };
  listeners.add(subscription);
  return () => listeners.delete(subscription);
}

function setOperatorRole(nextRole) {
  role = nextRole === "OPERATOR" ? "OPERATOR" : "PUBLIC";
  for (const subscription of listeners) {
    if (subscription.isActive()) {
      subscription.listener(role);
    } else {
      listeners.delete(subscription);
    }
  }
}

export async function loadOperatorSession(options = {}) {
  if (!sessionRequest) {
    sessionRequest = api
      .get("/api/auth/session", options)
      .then((session) => {
        setOperatorRole(session?.role);
        return role;
      })
      .finally(() => {
        sessionRequest = null;
      });
  }
  return sessionRequest;
}

export async function signInOperator(password, options = {}) {
  const session = await api.post(
    "/api/auth/login",
    { password },
    options,
  );
  setOperatorRole(session?.role);
  return role;
}

export async function signOutOperator(options = {}) {
  const session = await api.post("/api/auth/logout", undefined, options);
  setOperatorRole(session?.role);
  return role;
}

document.addEventListener("operator-session-expired", () => {
  setOperatorRole("PUBLIC");
});
