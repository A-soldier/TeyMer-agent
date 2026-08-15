"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getAuthStatus, login, setup } from "@/core/auth";

export default function LoginPage() {
  const [mode, setMode] = useState<"loading" | "setup" | "login">("loading");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const router = useRouter();

  useEffect(() => {
    getAuthStatus()
      .then((s) => {
        if (s.disabled) router.replace("/chat");
        else setMode(s.needs_setup ? "setup" : "login");
      })
      .catch(() => setMode("login"));
  }, [router]);

  async function submit() {
    try {
      if (mode === "setup") await setup(email, password);
      else await login(email, password);
      router.replace("/chat");
    } catch (e) {
      alert((e as Error).message);
    }
  }

  if (mode === "loading") return <div className="muted" style={{ padding: 40 }}>加载中…</div>;

  const isSetup = mode === "setup";
  return (
    <div className="auth-card">
      <div className="logo">
        <img src="/TeyMer-logo.jpg" alt="TeyMer" />
        <b>TeyMer · 天冥</b>
      </div>
      <h2>{isSetup ? "初始化管理员" : "登录"}</h2>
      <input placeholder="邮箱" value={email} onChange={(e) => setEmail(e.target.value)} />
      <input placeholder="密码" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      <button onClick={submit}>{isSetup ? "创建并进入" : "登录"}</button>
    </div>
  );
}
