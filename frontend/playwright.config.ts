import { defineConfig } from "@playwright/test";
import { tmpdir } from "node:os";
import { join } from "node:path";
export default defineConfig({
  testDir: "tests",
  use: {
    baseURL: "http://127.0.0.1:5179",
    channel: process.env.CHROME_CHANNEL || undefined,
  },
  webServer: [
    {
      command:
        "../backend/.venv/bin/python -m uvicorn app.main:app --app-dir ../backend --port 8179",
      env: {
        AI_MODE: "mock",
        DATABASE_URL:
          "sqlite:///" + join(tmpdir(), "knowlens-test-" + process.pid + ".db"),
      },
      url: "http://127.0.0.1:8179/api/v1/health",
    },
    {
      command: "npm run dev -- --port 5179 --strictPort",
      env: { BACKEND_URL: "http://127.0.0.1:8179" },
      url: "http://127.0.0.1:5179",
    },
  ],
});
