// 文件（artifact）下载地址与显示名
export function artifactUrl(threadId: string, path: string): string {
  const rel = path.replace(/^\/mnt\/user-data\//, "");
  return `/api/threads/${threadId}/artifacts/${rel}`;
}

export function artifactName(path: string): string {
  return path.split("/").pop() || path;
}
