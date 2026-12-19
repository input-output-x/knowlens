export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  if (import.meta.env.VITE_PUBLIC_DEMO === "true") {
    const { demo } = await import("./demo");
    return demo(path, method, body as Parameters<typeof demo>[2]) as T;
  }
  const r = await fetch("/api/v1/" + path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!r.ok)
    throw new Error(
      (await r.json().catch(() => null))?.detail?.toString() || r.statusText,
    );
  return r.status === 204 ? (undefined as T) : await r.json();
}
