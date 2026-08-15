// 模型列表
import { api } from "./api";

export type Model = { name: string; display_name?: string };

export const listModels = () => api<{ models: Model[] }>("/api/models");
