export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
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
