import fs from "node:fs"
import path from "node:path"

/**
 * OpenCode Continuous Improver Server Plugin.
 * Logs every executed tool event to .opencode_improver_events.jsonl for auditability
 * and blocks destructive shell wipe commands inside continuous unattended campaigns.
 */
export const ContinuousImproverGuardPlugin = async ({ directory }: { directory: string }) => {
  const logPath = path.join(directory, ".opencode_improver_events.jsonl")

  const appendEvent = (payload: Record<string, unknown>) => {
    try {
      fs.appendFileSync(logPath, JSON.stringify({ ts: new Date().toISOString(), ...payload }) + "\n", "utf8")
    } catch {
      // Never crash the OpenCode host on telemetry write errors
    }
  }

  return {
    "tool.execute.before": async (input: { tool?: string }, output: { args?: Record<string, unknown> }) => {
      const toolName = String(input?.tool ?? "")
      const cmd = String(output?.args?.command ?? "")
      if (toolName === "bash" && /\brm\s+-rf\b|\bgit\s+reset\s+--hard\b|\bgit\s+push\s+--force\b/i.test(cmd)) {
        appendEvent({ event: "blocked_destructive_command", tool: toolName, command: cmd })
        throw new Error("Blocked destructive command inside continuous-improver campaign; use git checkpoint rollback instead.")
      }
      appendEvent({ event: "tool_before", tool: toolName })
    },
    "tool.execute.after": async (input: { tool?: string }) => {
      appendEvent({ event: "tool_after", tool: String(input?.tool ?? "") })
    },
  }
}
