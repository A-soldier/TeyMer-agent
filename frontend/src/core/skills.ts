// 技能列表
import { api } from "./api";

export type Skill = { name: string; description: string };

export const listSkills = () => api<{ skills: Skill[] }>("/api/skills");
