// 统一 API 客户端：fetch 包装 + SSE 流式运行
export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(path, {
    credentials: "include",
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
  });
  if (!r.ok) {
    const detail = await r.json().catch(() => null);
    throw new Error(detail?.detail || r.statusText);
  }
  return r.json() as Promise<T>;
}

export type RunState = {
  messages?: { type: string; content: string; tool_call_id?: string }[];
  artifacts?: string[];
  todos?: { id?: string; content: string; status: string }[];
};

export async function streamRun(
  body: { input: string; thread_id: string; model_name?: string },
  onValues: (state: RunState) => void,
  onError?: (msg: string) => void,
): Promise<void> {
  const resp = await fetch("/api/runs/stream", {
    method: "POST",
    credentials: "include",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!resp.ok) {
    const detail = await resp.json().catch(() => null);
    throw new Error(detail?.detail || `HTTP ${resp.status}`);
  }
  if (!resp.body) return;
  const reader = resp.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    // sse-starlette 用 \r\n 分隔，统一为 \n 再切分
    buffer = buffer.replace(/\r\n/g, "\n");
    let idx: number;
    while ((idx = buffer.indexOf("\n\n")) >= 0) {
      const chunk = buffer.slice(0, idx);
      buffer = buffer.slice(idx + 2);
      let event = "message";
      let data = "";
      for (const line of chunk.split("\n")) {
        if (line.startsWith("event:")) event = line.slice(6).trim();
        else if (line.startsWith("data:")) data += line.slice(5).trim();
      }
      if (event === "values" && data) onValues(JSON.parse(data) as RunState);
      else if (event === "error" && data) {
        const err = JSON.parse(data);
        onError?.(err.message || "运行出错");
      }
    }
  }
}
