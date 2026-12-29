import { useState, useEffect } from "react";
import { api, message } from "../api";

export default function useResource(url, poll = false) {
  const [state, setState] = useState({});
  const [version, setVersion] = useState(0);
  useEffect(() => {
    if (!url) return;
    const controller = new AbortController();
    let timer;
    async function load() {
      try {
        const data = await api.get(url, { signal: controller.signal });
        setState({ url, data });
        if (!poll) return;
        const runs = Array.isArray(data) ? data : [data];
        if (runs.some((run) => run.busy)) timer = setTimeout(load, 2500);
      } catch (error) {
        if (!controller.signal.aborted)
          setState({ url, error: message(error) });
      }
    }
    load();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [url, version, poll]);
  return {
    ...(state.url === url ? state : {}),
    refresh: () => {
      setState({});
      setVersion((v) => v + 1);
    },
  };
}
