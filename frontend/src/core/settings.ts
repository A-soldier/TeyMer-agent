// 设置 / 功能开关
import { api } from "./api";

export type Features = { agents_api: boolean; browser_control: boolean };

export const getFeatures = () => api<Features>("/api/features");
