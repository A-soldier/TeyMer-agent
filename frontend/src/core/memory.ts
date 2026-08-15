// 长期记忆
import { api } from "./api";

export const listMemory = () => api<{ facts: string[] }>("/api/memory");
