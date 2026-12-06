import { Skull, Zap } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { fetchJson } from "@/lib/utils";

type Persona = {
  key: string;
  tagline: string;
  demo_script?: string;
  osc_address_prefix?: string;
  board_key?: string;
};

type PersonasPayload = {
  personas?: Persona[];
  session?: { persona_key?: string };
};

type WsFrame = {
  type: string;
  bands?: Record<string, Record<string, number>>;
  status?: { streaming?: boolean; connected?: boolean };
};

function pickTelemetryChannel(
  bands: Record<string, Record<string, number>>,
): Record<string, number> {
  const names = Object.keys(bands);
  const prefer = ["Cz", "C3", "C4", "Fz"];
  for (const name of prefer) {
    if (bands[name]) return bands[name];
  }
  return names.length > 0 ? bands[names[0]] : {};
}

function meterValue(bands: Record<string, number>, key: string): number {
  const raw = bands[key] ?? 0;
  const scaled = Math.min(1, Math.max(0, Math.log10(raw + 1e-12) + 12) / 14);
  return scaled;
}

export function Dive() {
  const [personas, setPersonas] = useState<Persona[]>([]);
  const [activeKey, setActiveKey] = useState("synthetic_prophet");
  const [launchNote, setLaunchNote] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [streaming, setStreaming] = useState(false);
  const [telemetry, setTelemetry] = useState({ calm: 0, focus: 0, hype: 0 });

  const loadPersonas = useCallback(async () => {
    const data = await fetchJson<PersonasPayload>("/api/fantasy/personas");
    setPersonas(data.personas ?? []);
    if (data.session?.persona_key) setActiveKey(data.session.persona_key);
  }, []);

  useEffect(() => {
    void loadPersonas().catch((e) => setError(String(e)));
  }, [loadPersonas]);

  useEffect(() => {
    const proto = window.location.protocol === "https:" ? "wss" : "ws";
    const host = window.location.host;
    const ws = new WebSocket(`${proto}://${host}/api/ws/eeg`);
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data) as WsFrame;
      if (msg.type !== "frame") return;
      setStreaming(Boolean(msg.status?.streaming));
      const ch = pickTelemetryChannel(msg.bands ?? {});
      setTelemetry({
        calm: meterValue(ch, "alpha"),
        focus: meterValue(ch, "beta"),
        hype: meterValue(ch, "gamma"),
      });
    };
    ws.onerror = () => setError("WebSocket lost — is the backend on :10759?");
    return () => ws.close();
  }, []);

  const launch = async (key: string) => {
    setError(null);
    setLaunchNote(null);
    try {
      const result = await fetchJson<{ success?: boolean; stand_in_note?: string; error?: string }>(
        "/api/fantasy/session",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ persona_key: key, launch: true }),
        },
      );
      if (result.error) setError(result.error);
      if (result.stand_in_note) setLaunchNote(result.stand_in_note);
      setActiveKey(key);
    } catch (e) {
      setError(String(e));
    }
  };

  const ringGlow = 0.35 + telemetry.focus * 0.65;

  return (
    <div className="space-y-6" data-testid="full-dive-page">
      <div className="relative overflow-hidden rounded-2xl border border-cyan-900/50 bg-gradient-to-br from-zinc-950 via-cyan-950/20 to-violet-950/30 p-8">
        <div
          className="pointer-events-none absolute inset-0 opacity-40"
          style={{
            background: `radial-gradient(circle at 50% 30%, rgba(34,211,238,${ringGlow}) 0%, transparent 55%)`,
          }}
        />
        <div className="relative flex flex-col items-center gap-4 text-center">
          <Skull className="h-14 w-14 text-cyan-300" />
          <h1 className="text-4xl font-black tracking-tight text-cyan-100">Full Dive</h1>
          <p className="text-xs font-mono uppercase tracking-widest text-violet-400">
            Kirito cosplay optional · not NerveGear · not Aincrad
          </p>
          <p className="max-w-xl text-sm text-zinc-300">
            The Black Swordsman dual-wields blades; you dual-wield alpha and beta. Same energy as
            SAO Full Dive, minus permadeath — gel, BrainFlow, and a helmet ring that actually
            responds to `/api/ws/eeg`.
          </p>
        </div>
      </div>

      {error && (
        <Card className="border-red-900/60 text-red-300">
          <p className="text-sm">{error}</p>
        </Card>
      )}
      {launchNote && (
        <Card className="border-amber-900/60 text-amber-200">
          <p className="text-sm">{launchNote}</p>
        </Card>
      )}

      <div className="grid gap-4 md:grid-cols-3">
        {personas.map((p) => (
          <Card
            key={p.key}
            className={`border-2 p-4 transition ${
              activeKey === p.key ? "border-cyan-500 bg-cyan-950/30" : "border-zinc-800"
            }`}
          >
            <div className="mb-2 text-xs font-mono uppercase text-violet-400">{p.key}</div>
            <p className="mb-3 text-sm text-zinc-200">{p.tagline}</p>
            <p className="text-xs text-zinc-500">{p.demo_script}</p>
            <Button className="mt-4 w-full" onClick={() => void launch(p.key)}>
              <Zap className="mr-2 h-4 w-4" />
              Enter dive
            </Button>
          </Card>
        ))}
      </div>

      <Card className="p-6">
        <h2 className="mb-4 text-lg font-semibold text-cyan-200">Pit lane telemetry</h2>
        <div className="mb-2 text-xs text-zinc-500">
          Stream: {streaming ? "LIVE" : "idle — launch a persona or start stream on Dashboard"}
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          {[
            ["CALM", telemetry.calm, "bg-violet-500"],
            ["FOCUS", telemetry.focus, "bg-cyan-400"],
            ["HYPE", telemetry.hype, "bg-amber-400"],
          ].map(([label, val, color]) => (
            <div key={label as string}>
              <div className="mb-1 flex justify-between text-xs font-mono">
                <span>{label}</span>
                <span>{Math.round((val as number) * 100)}%</span>
              </div>
              <div className="h-3 overflow-hidden rounded-full bg-zinc-800">
                <div
                  className={`h-full ${color as string} transition-all duration-200`}
                  style={{ width: `${Math.round((val as number) * 100)}%` }}
                />
              </div>
            </div>
          ))}
        </div>
        <div
          className="mx-auto mt-8 h-32 w-32 rounded-full border-4 border-cyan-500/50"
          style={{
            boxShadow: `0 0 ${24 + telemetry.focus * 48}px rgba(34,211,238,${0.3 + telemetry.focus * 0.5})`,
          }}
          aria-hidden
        />
      </Card>

      <Card className="border-zinc-800 p-4 text-sm text-zinc-400">
        <span className="text-zinc-500">Long read:</span>{" "}
        <Link
          className="text-cyan-400 underline hover:text-cyan-300"
          to="/help?doc=full_dive_north_star"
        >
          North star (gearheads)
        </Link>
        {" · "}
        <Link
          className="text-cyan-400 underline hover:text-cyan-300"
          to="/help?doc=full_dive_implications"
        >
          Implications essay
        </Link>{" "}
        — society when logout works; we skip the SAO death-game trope on purpose.
      </Card>
    </div>
  );
}
