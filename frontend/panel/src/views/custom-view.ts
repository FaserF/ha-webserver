import { html, type TemplateResult } from "lit";
import {
  fmtNumber,
  fmtPercent,
  fmtValue,
  renderAsyncView,
  renderStandardPanel,
  type HaRepoMeta,
  type OverviewHassApi,
  type StandardPanelDiagnosticItem,
  type StandardPanelHealthItem,
  type StandardPanelKpi,
  type StandardPanelOptions,
} from "@faserf/ha-ui";

export interface CustomViewOptions {
  activeSection?: NonNullable<StandardPanelOptions["activeSection"]>;
  onSectionChange?: (section: NonNullable<StandardPanelOptions["activeSection"]>) => void;
  onRefresh?: () => void;
  onOpenConfig?: () => void;
}

export interface WebserverSnapshot {
  totalEntities: number;
  onlineCount: number;
  unavailableCount: number;
  activeConnections: number | null;
  cacheHitRatio: number | null;
  errors4xx: number | null;
  errors5xx: number | null;
  health: StandardPanelHealthItem[];
  diagnostics: StandardPanelDiagnosticItem[];
}

function parseNumericState(value: string | undefined): number | null {
  if (value === undefined || value === "unknown" || value === "unavailable") {
    return null;
  }
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

export function buildWebserverSnapshot(
  hass: OverviewHassApi | undefined,
  meta: HaRepoMeta,
): WebserverSnapshot | null {
  const states = hass?.states;
  if (!states) {
    return null;
  }
  const entries = Object.entries(states).filter(
    ([entityId]) =>
      entityId.includes("webserver") ||
      entityId.includes("nginx") ||
      entityId.includes(meta.domain),
  );
  if (entries.length === 0) {
    return null;
  }

  let onlineCount = 0;
  let unavailableCount = 0;
  let activeConnections: number | null = null;
  let cacheHitRatio: number | null = null;
  let errors4xx: number | null = null;
  let errors5xx: number | null = null;
  const health: StandardPanelHealthItem[] = [];

  for (const [entityId, entity] of entries) {
    const rawState = entity.state;
    const isUnavail = rawState === "unavailable" || rawState === "unknown";
    if (isUnavail) {
      unavailableCount += 1;
    } else {
      onlineCount += 1;
    }
    const label = String(entity.attributes?.friendly_name ?? entityId);
    if (entityId.includes("active_connection")) {
      activeConnections = parseNumericState(rawState);
    } else if (entityId.includes("cache_hit")) {
      cacheHitRatio = parseNumericState(rawState);
    } else if (entityId.includes("4xx")) {
      errors4xx = parseNumericState(rawState);
    } else if (entityId.includes("5xx")) {
      errors5xx = parseNumericState(rawState);
    }
    health.push({
      id: entityId,
      label,
      status: isUnavail ? "warn" : "ok",
      detail: `${entityId}: ${fmtValue(rawState)}`,
      updatedAt: entity.last_updated ?? entity.last_changed ?? null,
    });
  }

  const diagnostics: StandardPanelDiagnosticItem[] = [
    { label: "Domain", value: meta.domain },
    { label: "Version", value: meta.version },
    { label: "Tracked Entities", value: entries.length },
    { label: "Online Entities", value: onlineCount },
    { label: "Unavailable Entities", value: unavailableCount },
    { label: "HTTP 4xx Errors", value: errors4xx ?? "N/A" },
    { label: "HTTP 5xx Errors", value: errors5xx ?? "N/A" },
  ];

  return {
    totalEntities: entries.length,
    onlineCount,
    unavailableCount,
    activeConnections,
    cacheHitRatio,
    errors4xx,
    errors5xx,
    health: health.slice(0, 12),
    diagnostics,
  };
}

export function renderCustomView(
  hass: OverviewHassApi | undefined,
  meta: HaRepoMeta,
  options: CustomViewOptions = {},
): TemplateResult {
  const snapshot = buildWebserverSnapshot(hass, meta);
  return renderAsyncView(
    {
      data: snapshot,
      emptyHeading: "No Webserver App telemetry yet",
      emptyDescription: "Ensure the Webserver App integration is configured and reporting entities.",
    },
    {
      onRetry: options.onRefresh,
      renderData: (data) => {
        const healthRatio =
          data.totalEntities > 0 ? data.onlineCount / data.totalEntities : 0;
        const kpis: StandardPanelKpi[] = [
          {
            id: "entities",
            label: "Entities Online",
            value: fmtNumber(data.onlineCount),
            sub: `${fmtPercent(healthRatio)} of ${fmtNumber(data.totalEntities)} reporting`,
            tone: data.unavailableCount === 0 ? "ok" : "warn",
          },
          {
            id: "connections",
            label: "Active Connections",
            value:
              data.activeConnections !== null
                ? fmtNumber(data.activeConnections)
                : "N/A",
            sub: "Live HTTP sessions",
            tone: "accent",
          },
          {
            id: "cache",
            label: "Cache Hit Ratio",
            value:
              data.cacheHitRatio !== null
                ? fmtPercent(data.cacheHitRatio / 100)
                : "N/A",
            sub: "Response cache efficiency",
            tone: "ok",
          },
          {
            id: "errors",
            label: "Error Counters",
            value:
              data.errors4xx !== null || data.errors5xx !== null
                ? `${fmtNumber(data.errors4xx ?? 0)} / ${fmtNumber(data.errors5xx ?? 0)}`
                : fmtNumber(data.unavailableCount),
            sub: "4xx / 5xx responses",
            tone: (data.errors5xx ?? 0) > 0 ? "err" : "neutral",
          },
        ];

        return renderStandardPanel({
          title: meta.name || "Webserver App",
          subtitle: "Server telemetry, cache health, and runtime diagnostics",
          version: meta.version,
          githubRepo: meta.githubRepo,
          activeSection: options.activeSection ?? "status",
          onSectionChange: options.onSectionChange,
          onRefresh: options.onRefresh,
          kpis,
          health: data.health,
          diagnostics: data.diagnostics,
          configContent: html`
            <div class="ha-std-card">
              <div class="ha-std-kpi-label">Configuration</div>
              <p class="ha-std-kpi-sub">
                Adjust host connection, polling interval, and endpoint settings in Home Assistant integration options.
              </p>
              ${options.onOpenConfig
                ? html`<button type="button" class="ha-std-refresh" @click=${options.onOpenConfig}>Open Settings</button>`
                : ""}
            </div>
          `,
          aboutContent: html`
            <p class="ha-std-kpi-sub">
              Monitors Webserver App availability, traffic metrics, cache efficiency, and error rates.
            </p>
          `,
        });
      },
    },
  ) as TemplateResult;
}
