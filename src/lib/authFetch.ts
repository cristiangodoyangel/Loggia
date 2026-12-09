import { siteConfig } from "../config/site";

const storage = siteConfig.storage;

export const getAccessToken = (): string | null =>
  localStorage.getItem(storage.accessToken);

export const clearSession = (): void => {
  localStorage.removeItem(storage.accessToken);
  localStorage.removeItem(storage.refreshToken);
  localStorage.removeItem(storage.isStaff);
  localStorage.removeItem(storage.user);
  window.dispatchEvent(new CustomEvent("loggia:auth-change"));
};

const refreshAccessToken = async (): Promise<boolean> => {
  const refresh = localStorage.getItem(storage.refreshToken);
  if (!refresh) return false;
  try {
    const res = await fetch(siteConfig.api.endpoints.refresh, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });
    if (!res.ok) return false;
    const data = await res.json();
    if (!data.access) return false;
    localStorage.setItem(storage.accessToken, data.access);
    return true;
  } catch {
    return false;
  }
};

export const authFetch = async (
  url: string,
  options: RequestInit = {},
): Promise<Response> => {
  const access = getAccessToken();
  const headers = new Headers(options.headers ?? {});
  if (access) headers.set("Authorization", `Bearer ${access}`);

  let res = await fetch(url, { ...options, headers });

  if (res.status === 401) {
    const refreshed = await refreshAccessToken();
    if (refreshed) {
      const retryHeaders = new Headers(options.headers ?? {});
      const newAccess = getAccessToken();
      if (newAccess) retryHeaders.set("Authorization", `Bearer ${newAccess}`);
      res = await fetch(url, { ...options, headers: retryHeaders });
    } else {
      clearSession();
    }
  }

  return res;
};
