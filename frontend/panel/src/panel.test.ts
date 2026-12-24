import { describe, expect, it } from "vitest";
import { resolveInitialPanelRoute, type HaRepoMeta } from "@faserf/ha-ui";
import { buildWebserverSnapshot } from "./views/custom-view";

const mockMeta = {
  domain: "webserver_app",
  name: "Webserver App",
  version: "1.1.1-dev0",
  githubRepo: "FaserF/ha-webserver",
} as HaRepoMeta;

describe("ha-webserver", () => {
  it("resolves initial panel route", () => {
    expect(resolveInitialPanelRoute({ startTab: "overview" }, "")).toEqual({
      tab: "overview",
      sysTab: "config",
    });
  });

  it("extracts webserver telemetry snapshot from hass states", () => {
    const snapshot = buildWebserverSnapshot(
      {
        states: {
          "sensor.webserver_active_connections": {
            entity_id: "sensor.webserver_active_connections",
            state: "18",
            attributes: { friendly_name: "Active Connections" },
          },
          "sensor.webserver_cache_hit_ratio": {
            entity_id: "sensor.webserver_cache_hit_ratio",
            state: "92.5",
            attributes: { friendly_name: "Cache Hit Ratio" },
          },
          "sensor.webserver_errors_5xx": {
            entity_id: "sensor.webserver_errors_5xx",
            state: "0",
            attributes: { friendly_name: "5xx Errors" },
          },
        },
      },
      mockMeta,
    );
    expect(snapshot).not.toBeNull();
    expect(snapshot?.onlineCount).toBe(3);
    expect(snapshot?.activeConnections).toBe(18);
    expect(snapshot?.cacheHitRatio).toBe(92.5);
    expect(snapshot?.errors5xx).toBe(0);
  });

  it("returns null when no matching entities exist", () => {
    expect(buildWebserverSnapshot({ states: {} }, mockMeta)).toBeNull();
  });
});
