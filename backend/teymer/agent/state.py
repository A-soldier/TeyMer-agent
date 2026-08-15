"""会话状态（ThreadState）。

基于 LangChain ``AgentState``（含 ``messages``），叠加带 reducer 的会话级通道。
砍掉了 ``promoted``/``delegations`` 及 delta-checkpoint 通道模式（始终 full 模式）。
"""

from __future__ import annotations

from typing import Annotated, NotRequired, TypedDict

from langchain.agents import AgentState

from teymer.agent.goal_state import GoalState


class SandboxState(TypedDict):
    sandbox_id: NotRequired[str | None]


class ThreadDataState(TypedDict):
    workspace_path: NotRequired[str | None]
    uploads_path: NotRequired[str | None]
    outputs_path: NotRequired[str | None]


class ViewedImageData(TypedDict):
    mime_type: str
    size: int
    actual_path: str


def merge_sandbox(existing: SandboxState | None, new: SandboxState | None) -> SandboxState | None:
    if new is None:
        return existing
    if existing is None:
        return new
    existing_id = existing.get("sandbox_id")
    new_id = new.get("sandbox_id")
    if existing_id == new_id:
        return existing
    raise ValueError(f"沙箱状态冲突：{existing_id!r} != {new_id!r}")


SandboxStateField = Annotated[NotRequired[SandboxState | None], merge_sandbox]


def merge_artifacts(existing: list[str] | None, new: list[str] | None) -> list[str]:
    if existing is None:
        return new or []
    if new is None:
        return existing
    return list(dict.fromkeys(existing + new))


def merge_viewed_images(existing: dict[str, ViewedImageData] | None, new: dict[str, ViewedImageData] | None) -> dict[str, ViewedImageData]:
    if existing is None:
        return new or {}
    if new is None:
        return existing
    if len(new) == 0:
        return {}
    return {**existing, **new}


def merge_todos(existing: list | None, new: list | None) -> list | None:
    if new is None:
        return existing
    return new


def merge_goal(existing: GoalState | None, new: GoalState | None) -> GoalState | None:
    if new is None:
        return existing
    return new


def merge_token_usage(existing: dict | None, new: dict | None) -> dict | None:
    if new is None:
        return existing
    if existing is None:
        return new
    merged = dict(existing)
    for k, v in new.items():
        merged[k] = merged.get(k, 0) + v
    return merged


class SkillEntry(TypedDict):
    name: str
    path: str
    description: str
    loaded_at: int


_SKILL_CONTEXT_MAX_ENTRIES = 8


def merge_skill_context(existing: list[SkillEntry] | None, new: list[SkillEntry] | None) -> list[SkillEntry]:
    if not new:
        return existing or []
    by_path: dict[str, SkillEntry] = {}
    order: list[str] = []
    for entry in existing or []:
        path = entry["path"]
        if path not in by_path:
            order.append(path)
        by_path[path] = entry
    for entry in new:
        path = entry["path"]
        if path in by_path:
            order.remove(path)
        order.append(path)
        by_path[path] = entry
    merged = [by_path[path] for path in order]
    return merged[-_SKILL_CONTEXT_MAX_ENTRIES:]


class ThreadState(AgentState):
    sandbox: SandboxStateField
    thread_data: NotRequired[ThreadDataState | None]
    title: NotRequired[str | None]
    artifacts: Annotated[list[str], merge_artifacts]
    todos: Annotated[list | None, merge_todos]
    goal: Annotated[GoalState | None, merge_goal]
    uploaded_files: NotRequired[list[dict] | None]
    viewed_images: Annotated[dict[str, ViewedImageData], merge_viewed_images]
    skill_context: Annotated[list[SkillEntry], merge_skill_context]
    summary_text: NotRequired[str | None]
    token_usage: Annotated[dict | None, merge_token_usage]
