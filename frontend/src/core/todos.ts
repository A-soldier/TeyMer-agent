// To-do 类型与状态提取
export type Todo = { id: string; content: string; status: "pending" | "in_progress" | "completed" };

export function extractTodos(state: { todos?: Todo[] } | undefined): Todo[] {
  return state?.todos || [];
}
