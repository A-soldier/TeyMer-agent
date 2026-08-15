"use client";

import { useCallback, useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import { useRouter } from "next/navigation";
import { getMe, logout } from "@/core/auth";
import { deleteThread, getThreadMessages, listThreads, listWorkspace, type Thread } from "@/core/threads";
import { listModels, type Model } from "@/core/models";
import { listSkills, type Skill } from "@/core/skills";
import { listMemory } from "@/core/memory";
import { streamRun } from "@/core/api";
import { extractArtifacts, extractMessages, extractTodos, type Msg, type Todo } from "@/core/messages";
import { artifactName, artifactUrl } from "@/core/artifacts";

export default function ChatPage() {
  const [user, setUser] = useState<{ email: string } | null>(null);
  const [threads, setThreads] = useState<Thread[]>([]);
  const [models, setModels] = useState<Model[]>([]);
  const [skills, setSkills] = useState<Skill[]>([]);
  const [facts, setFacts] = useState<string[]>([]);
  const [threadId, setThreadId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [artifacts, setArtifacts] = useState<string[]>([]);
  const [todos, setTodos] = useState<Todo[]>([]);
  const [files, setFiles] = useState<string[]>([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [model, setModel] = useState<string>("");
  const router = useRouter();

  const loadThreads = useCallback(async () => {
    try {
      setThreads((await listThreads()).threads);
    } catch {
      /* 未登录 */
    }
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const me = await getMe();
        setUser(me.user);
      } catch {
        router.replace("/login");
        return;
      }
      loadThreads();
      listModels().then((r) => setModels(r.models)).catch(() => {});
      listSkills().then((r) => setSkills(r.skills)).catch(() => {});
      listMemory().then((r) => setFacts(r.facts)).catch(() => {});
    })();
  }, [router, loadThreads]);

  async function loadWorkspace(tid: string) {
    try {
      setFiles((await listWorkspace(tid)).files || []);
    } catch {
      setFiles([]);
    }
  }

  async function selectThread(tid: string) {
    setThreadId(tid);
    setMessages([]);
    setArtifacts([]);
    setTodos([]);
    loadWorkspace(tid);
    try {
      const r = await getThreadMessages(tid);
      setMessages(r.messages || []);
      setArtifacts(r.artifacts || []);
      setTodos(r.todos || []);
    } catch {
      setMessages([]);
    }
  }

  function newChat() {
    setThreadId(null);
    setMessages([]);
    setArtifacts([]);
    setTodos([]);
    setFiles([]);
  }

  async function delThread(tid: string) {
    try {
      await deleteThread(tid);
      if (tid === threadId) newChat();
      loadThreads();
    } catch {
      /* 忽略 */
    }
  }

  function activateSkill(name: string) {
    setInput(`/${name} `);
  }

  async function send() {
    const text = input.trim();
    if (!text || streaming) return;
    setInput("");
    setStreaming(true);
    setMessages((prev) => [...prev, { type: "human", content: text }]);
    const tid = threadId || crypto.randomUUID();
    setThreadId(tid);
    try {
      await streamRun(
        { input: text, thread_id: tid, model_name: model || undefined },
        (state) => {
          setMessages(extractMessages(state));
          setArtifacts(extractArtifacts(state));
          setTodos(extractTodos(state));
        },
        (msg) => setMessages((prev) => [...prev, { type: "ai", content: `出错：${msg}` }]),
      );
    } catch (e) {
      setMessages((prev) => [...prev, { type: "ai", content: `出错：${(e as Error).message}` }]);
    } finally {
      setStreaming(false);
      loadThreads();
      loadWorkspace(tid);
    }
  }

  async function doLogout() {
    await logout();
    router.replace("/login");
  }

  const currentTitle = threadId ? threads.find((t) => t.thread_id === threadId)?.title : null;

  return (
    <div className="container">
      <aside className="sidebar">
        <div className="brand">
          <img src="/TeyMer-logo.jpg" alt="TeyMer" />
          <div className="name">
            TeyMer
            <small>天冥</small>
          </div>
        </div>
        <button className="new" onClick={newChat}>+ 新会话</button>

        <div className="threads">
          {threads.map((t) => (
            <div key={t.thread_id} className="thread-row">
              <button
                className={`thread ${t.thread_id === threadId ? "active" : ""}`}
                onClick={() => selectThread(t.thread_id)}
                title={t.title || t.thread_id}
              >
                {t.title || t.thread_id.slice(0, 8)}
              </button>
              <button className="del" onClick={() => delThread(t.thread_id)} title="删除">×</button>
            </div>
          ))}
        </div>

        <details className="panel" open={skills.length > 0 && skills.length <= 4}>
          <summary>技能 <span className="count">{skills.length}</span></summary>
          <div className="panel-body">
            {skills.length === 0 && <div className="muted">暂无</div>}
            {skills.map((s) => (
              <div key={s.name} className="skill-item" onClick={() => activateSkill(s.name)} title={s.description}>
                <span className="skill-name">{s.name}</span>
                <span className="muted">{s.description}</span>
              </div>
            ))}
          </div>
        </details>

        <details className="panel" open={facts.length > 0 && facts.length <= 4}>
          <summary>记忆 <span className="count">{facts.length}</span></summary>
          <div className="panel-body">
            {facts.length === 0 && <div className="muted">暂无</div>}
            {facts.map((f, i) => <div key={i} className="fact-item">· {f}</div>)}
          </div>
        </details>
      </aside>

      <main className="main">
        <div className="header">
          <div className="title">
            <img src="/TeyMer-logo.jpg" alt="" />
            <span>{currentTitle || "新会话"}</span>
          </div>
          <div className="right">
            <select value={model} onChange={(e) => setModel(e.target.value)}>
              <option value="">默认模型</option>
              {models.map((m) => (
                <option key={m.name} value={m.name}>{m.display_name || m.name}</option>
              ))}
            </select>
            <span className="muted">{user?.email}</span>
            <button className="logout" onClick={doLogout}>退出</button>
          </div>
        </div>

        {messages.length === 0 ? (
          <div className="welcome">
            <img src="/TeyMer-logo.jpg" alt="TeyMer" />
            <h2>TeyMer · 天冥</h2>
            <div className="hint">
              一个会思考、也会执行的智能体。你可以让它做研究、写报告、分析数据、做 PPT、写代码、生成网页……<br />
              试试输入「/ppt-generation 做一个演示」或「帮我调研一下 XX」。
            </div>
          </div>
        ) : (
          <div className="messages">
            {messages.map((m, i) => {
              const cls = m.type === "human" ? "user" : m.type === "tool" ? "tool" : "ai";
              return (
                <div key={i} className={`msg ${cls}`}>
                  {m.type === "ai" ? <ReactMarkdown>{m.content}</ReactMarkdown> : m.content}
                </div>
              );
            })}
            {streaming && <div className="muted" style={{ paddingLeft: 8 }}>思考中…</div>}
          </div>
        )}

        <div className="composer">
          <textarea
            placeholder="输入消息，Enter 发送（Shift+Enter 换行）"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                send();
              }
            }}
          />
          <button onClick={send} disabled={streaming || !input.trim()}>发送</button>
        </div>
      </main>

      <aside className="sidepanel">
        <div className="section">
          <h3>工作区</h3>
          {files.length === 0 ? (
            <div className="empty">暂无文件</div>
          ) : (
            <div className="file-tree">
              {files.map((f, i) => (
                <div key={i} className="file-row"><span className="icon">📄</span>{f}</div>
              ))}
            </div>
          )}
        </div>
        <div className="section">
          <h3>交付文件</h3>
          {artifacts.length === 0 ? (
            <div className="empty">暂无</div>
          ) : (
            artifacts.map((a, i) => (
              <a key={i} className="artifact" href={artifactUrl(threadId || "", a)} download={artifactName(a)}>
                <span className="file-icon">📄</span>
                <span className="file-name">{artifactName(a)}</span>
              </a>
            ))
          )}
        </div>
        <div className="section">
          <h3>任务</h3>
          {todos.length === 0 ? (
            <div className="empty">暂无</div>
          ) : (
            todos.map((t, i) => (
              <div key={i} className={`todo ${t.status || "pending"}`}>
                <span className="dot" />
                <span>{t.content}</span>
              </div>
            ))
          )}
        </div>
      </aside>
    </div>
  );
}
