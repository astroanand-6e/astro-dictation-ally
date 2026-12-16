import { listen } from "@tauri-apps/api/event";
import React, { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import "./NotchWidget.css";
import { commands, events } from "@/bindings";
import type {
  AgentSessionStatusEvent,
  HistoryUpdatePayload,
} from "@/bindings";

// Number of reactive bars in the notch waveform. Narrower than the
// RecordingOverlay's 9 bars (WAVE_BARS in overlay/RecordingOverlay.tsx) because
// the notch itself is a tighter physical space to extend visually.
const WAVE_BARS = 6;

type NotchActivity = "idle" | "recording" | "working" | "agent";

/**
 * The notch surface: a status-only widget meant to live directly under the
 * physical camera housing on notched MacBooks (see docs/UI-REDESIGN.md §3 for
 * the window-hosting plan — this component only renders content, it assumes
 * whatever window/panel hosts it is already sized+positioned to the notch).
 *
 * Deliberately NOT the dictation overlay (`overlay/RecordingOverlay.tsx`) and
 * NOT reused by it — docs/PRODUCT-SURFACES.md requires the two surfaces to
 * stay visually distinct so the user's eyes can tell them apart without
 * reading text. This widget is a glanceable status strip, not a control
 * panel: one activity at a time, a cancel affordance when something is
 * running, and the last transcript once things go quiet.
 */
const NotchWidget: React.FC = () => {
  const { t } = useTranslation();
  const [activity, setActivity] = useState<NotchActivity>("idle");
  const [levels, setLevels] = useState<number[]>(Array(WAVE_BARS).fill(0));
  const [workLabel, setWorkLabel] = useState("");
  const [lastTranscript, setLastTranscript] = useState("");
  const smoothedLevelsRef = useRef<number[]>(Array(16).fill(0));

  useEffect(() => {
    const unlistenPromises = [
      listen("show-overlay", (event) => {
        const state = event.payload as string;
        if (state === "recording" || state === "streaming") {
          setActivity("recording");
        } else if (state === "transcribing" || state === "processing") {
          setActivity("working");
          setWorkLabel(
            state === "processing"
              ? t("notch.processing")
              : t("notch.transcribing"),
          );
        }
      }),
      listen("hide-overlay", () => {
        setActivity((prev) => (prev === "agent" ? prev : "idle"));
      }),
      listen<number[]>("mic-level", (event) => {
        const newLevels = event.payload;
        const smoothed = smoothedLevelsRef.current.map((prev, i) => {
          const target = newLevels[i] || 0;
          return prev * 0.7 + target * 0.3;
        });
        smoothedLevelsRef.current = smoothed;
        setLevels(smoothed.slice(0, WAVE_BARS));
      }),
      events.agentSessionStatusEvent.listen((event) => {
        const payload: AgentSessionStatusEvent = event.payload;
        if (payload.status === "running") {
          setActivity("agent");
        } else {
          setActivity("idle");
        }
      }),
      events.historyUpdatePayload.listen((event) => {
        const payload: HistoryUpdatePayload = event.payload;
        if (payload.action === "added" || payload.action === "updated") {
          const text =
            payload.entry.post_processed_text || payload.entry.transcription_text;
          if (text) setLastTranscript(text);
        }
      }),
    ];

    return () => {
      unlistenPromises.forEach((p) => p.then((fn) => fn()));
    };
  }, [t]);

  const waveform = (
    <div className="notch-wave">
      {levels.map((v, i) => (
        <i
          key={i}
          style={{
            height: `${Math.max(2, Math.min(12, 2 + Math.pow(v, 0.7) * 10))}px`,
          }}
        />
      ))}
    </div>
  );

  const cancelBtn = (
    <button
      className="notch-cancel"
      aria-label={t("notch.cancel")}
      onClick={() => commands.cancelOperation()}
    >
      <svg viewBox="0 0 16 16" aria-hidden="true">
        <path
          d="M4 4 L12 12 M12 4 L4 12"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
      </svg>
    </button>
  );

  if (activity === "idle") {
    return (
      <div className="notch-stage">
        <div className="notch-pill notch-pill--idle" aria-hidden="true" />
        {lastTranscript && (
          <div className="notch-transcript">{lastTranscript}</div>
        )}
      </div>
    );
  }

  return (
    <div className="notch-stage">
      <div className={`notch-pill notch-pill--${activity}`}>
        {activity === "recording" && (
          <div className="notch-row">
            <span className="notch-dot" />
            {waveform}
            {cancelBtn}
          </div>
        )}
        {activity === "working" && (
          <div className="notch-row">
            <span className="notch-spinner" />
            <span className="notch-label">{workLabel}</span>
            {cancelBtn}
          </div>
        )}
        {activity === "agent" && (
          <div className="notch-row">
            <span className="notch-spinner" />
            <span className="notch-label">{t("notch.agentWorking")}</span>
            {cancelBtn}
          </div>
        )}
      </div>
    </div>
  );
};

export default NotchWidget;
