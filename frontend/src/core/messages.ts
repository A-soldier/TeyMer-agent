// 消息 / 文件 / 任务的状态提取
export type Msg = { type: string; content: string; tool_call_id?: string };
export type Todo = { id?: string; content: string; status: string };

export function extractMessages(state: { messages?: Msg[] } | undefined): Msg[] {
  return state?.messages || [];
}

export function extractArtifacts(state: { artifacts?: string[] } | undefined): string[] {
  return state?.artifacts || [];
}

export function extractTodos(state: { todos?: Todo[] } | undefined): Todo[] {
  return state?.todos || [];
}
