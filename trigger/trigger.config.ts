import { defineConfig } from "@trigger.dev/sdk/v3";

/**
 * Trigger.dev project config. The `project` ref ties this code to your
 * Trigger.dev project (find it in the dashboard URL / project settings).
 * We read it from the environment so no id is hard-coded in the repo.
 */
export default defineConfig({
  project: process.env.TRIGGER_PROJECT_REF ?? "proj_REPLACE_ME",
  dirs: ["./src/trigger"],
  // Default max run time for tasks (seconds); individual tasks can override.
  maxDuration: 900,
  // Retries apply per task run. If a step throws, Trigger.dev re-runs the task.
  retries: {
    enabledInDev: false,
    default: {
      maxAttempts: 3,
      factor: 2,
      minTimeoutInMs: 2000,
      maxTimeoutInMs: 30000,
      randomize: true,
    },
  },
});
