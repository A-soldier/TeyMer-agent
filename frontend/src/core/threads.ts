// 会话：列表、创建、删除
import { api } from "./api";

export type Thread = { thread_id: string; title?: string; status: string };

export const listThreads = () => api<{ threads: Thread[] }>("/api/threads");
export const createThread = (title?: string) =>
  api<{ thread_id: string }>("/api/threads", { method: "POST", body: JSON.stringify({ title }) });
export const deleteThread = (threadId: string) => api(`/api/threads/${threadId}`, { method: "DELETE" });
export const listWorkspace = (threadId: string) => api<{ files: string[] }>(`/api/threads/${threadId}/workspace`);
export const getThreadMessages = (threadId: string) =>
  api<{
    messages: { type: string; content: string; tool_call_id?: string }[];
    artifacts?: string[];
    todos?: { id?: string; content: string; status: string }[];
  }>(`/api/threads/${threadId}/messages`);
