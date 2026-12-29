import axios from "axios";

export const api = axios.create({
  baseURL: "/api",
  headers: { "X-IssuePilot": "1" },
  timeout: 90_000,
});

export function message(error) {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (error.response?.status === 422) {
    const field = detail?.[0]?.loc?.at(-1);
    if (field === "files") return "Select at most 100 editable files.";
    if (field === "key") return "Invalid run ID.";
    return "Check the repository name and issue number.";
  }

  return "Cannot reach IssuePilot. Check that the API is running and try again.";
}

function handleRequestError(error) {
  if (error.response?.status === 401 && error.config?.url !== "/login") {
    window.dispatchEvent(new Event("signed-out"));
  }

  throw error;
}

api.interceptors.response.use((response) => response.data, handleRequestError);
