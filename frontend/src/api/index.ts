export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const base = import.meta.env.VITE_API_BASE_URL || "";
  if (!base && import.meta.env.VITE_PUBLIC_DEMO === "true") {
    const { demo } = await import("./demo");
    return demo(path, method, body as Parameters<typeof demo>[2]) as T;
  }
  const headers: Record<string,string> = {"Content-Type": "application/json"};
  if (base) {
    const session=localStorage.getItem("knowlens.session") || crypto.randomUUID();
    localStorage.setItem("knowlens.session",session);
    headers["X-KnowLens-Session"]=session;
  }
  const r = await fetch(base + "/api/v1/" + path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!r.ok)
    throw new Error(
      (await r.json().catch(() => null))?.detail?.toString() || r.statusText,
    );
  return r.status === 204 ? (undefined as T) : await r.json();
}
