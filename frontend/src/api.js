
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const AUTH_STORAGE_KEY = "supportflow.auth";

export function getAuth() {
  try {
    const stored = localStorage.getItem(AUTH_STORAGE_KEY);

    if (!stored) return null;

    const auth = JSON.parse(stored);

    if (
      !auth?.accessToken ||
      !auth?.user?.id ||
      !Array.isArray(auth.workspaces) ||
      !auth.activeWorkspaceId ||
      !auth.workspaces.some(
        (workspace) => workspace.id === auth.activeWorkspaceId
      )
    ) {
      return null;
    }

    return auth;
  } catch {
    return null;
  }
}

export function saveAuth(authResponse) {
  const workspaces = authResponse.workspaces || [];

  const auth = {
    accessToken: authResponse.access_token,
    user: authResponse.user,
    workspaces,
    activeWorkspaceId: workspaces[0]?.id || null,
  };

  if (!auth.accessToken || !auth.user?.id || workspaces.length === 0) {
    throw new Error("The server returned an incomplete authentication response.");
  }

  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(auth));

  return auth;
}

export function updateActiveWorkspace(workspaceId) {
  const auth = getAuth();

  if (!auth) {
    throw new Error("Your session has expired. Please sign in again.");
  }

  const hasAccess = auth.workspaces.some(
    (workspace) => workspace.id === workspaceId
  );

  if (!hasAccess) {
    throw new Error("You do not have access to this workspace.");
  }

  const updatedAuth = {
    ...auth,
    activeWorkspaceId: workspaceId,
  };

  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(updatedAuth));

  return updatedAuth;
}

export function clearAuth() {
  localStorage.removeItem(AUTH_STORAGE_KEY);
}

export async function apiFetch(path, options = {}) {
  const auth = getAuth();
  const headers = new Headers(options.headers || {});

  if (auth?.accessToken) {
    headers.set("Authorization", `Bearer ${auth.accessToken}`);
  }

  if (auth?.activeWorkspaceId) {
    headers.set("X-Workspace-ID", auth.activeWorkspaceId);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 401 && auth?.accessToken) {
    clearAuth();
    window.dispatchEvent(new Event("supportflow:unauthorized"));
  }

  return response;
}

export { API_BASE_URL };
