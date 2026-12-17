import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  Series,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export type BadgeTone = "danger" | "success" | "gold" | "mana" | "neutral";
export type BackgroundTheme =
  | "canyon"
  | "dungeon"
  | "graveyard"
  | "arena"
  | "capital"
  | "blackout"
  | "tavern_hall"
  | "town_street"
  | "cavern_glow";
export type ExpressionPose =
  | "neutral"
  | "smug"
  | "angry"
  | "scared"
  | "sick"
  | "knocked_out"
  | "surprised"
  | "asleep"
  | "cocky"
  | "worried";
export type StickProp =
  | "healer_staff"
  | "necromancer_hood"
  | "headband"
  | "crown"
  | "sword"
  | "dagger"
  | "glowing_purple_eye"
  | "glowing_aura";
export type MonsterKind =
  | "wyvern"
  | "wolf"
  | "skeleton"
  | "colossus"
  | "demon_king"
  | "archon";
export type LootItemKind =
  | "ring"
  | "core"
  | "sword"
  | "key"
  | "crown"
  | "broom"
  | "tome"
  | "scroll"
  | "shards"
  | "mystery";
export type BeatAction =
  | "idle_bob"
  | "walk_waddle"
  | "lunge"
  | "knockback"
  | "camera_zoom"
  | "stat_popup";
export type BeatSfx =
  | "whoosh"
  | "hit"
  | "ding"
  | "levelup"
  | "bell"
  | "roar"
  | "pop"
  | "sparkle"
  | "shock";
export type ShotKind = "wide" | "closeup" | "item_focus" | "spotlight";
export type CompanionKind = "wyvern_baby" | "soul_cat";

export interface CaptionChunk {
  text: string;
  startFrame: number;
  endFrame: number;
}

export interface CrowdMember {
  tunicColor: string;
  pose?: ExpressionPose;
  props?: StickProp[];
  label?: string | null;
}

export interface BossHud {
  name: string;
  hpPercent: number;
}

export interface StatCompare {
  leftTitle: string;
  leftValue: string;
  rightTitle: string;
  rightValue: string;
  leftTone?: BadgeTone;
  rightTone?: BadgeTone;
}

export interface VisualBeat {
  startFrame: number;
  endFrame: number;
  action: BeatAction;
  sfx?: BeatSfx | null;
  callout?: string | null;
  calloutTone?: BadgeTone;
  calloutStyle?: "impact" | "pill";
  locationTag?: string | null;
  topLeftTag?: string | null;
  levelTag?: string | null;
  sideNote?: string | null;
  speechBubble?: string | null;
  statCompare?: StatCompare | null;
  heroPose?: ExpressionPose;
  endHeroPose?: ExpressionPose | null;
  heroProps?: StickProp[];
  backpackCount?: number;
  lootBeam?: boolean;
  lootItem?: LootItemKind;
  popItem?: LootItemKind | null;
  popMystery?: boolean;
  shot?: ShotKind;
  companion?: CompanionKind | null;
  enemyKind?: MonsterKind | null;
  enemyPose?: ExpressionPose;
  crowd?: CrowdMember[];
  endCrowdPose?: ExpressionPose | null;
  bossHud?: BossHud | null;
  blackoutEyesColor?: "gold" | "purple";
}

export interface SceneData {
  id: string;
  durationInFrames: number;
  theme?: BackgroundTheme;
  tunicColor?: string;
  narration: string;
  audio?: string | null;
  captions: CaptionChunk[];
  beats: VisualBeat[];
}

export interface StoryData {
  title: string;
  fps: number;
  width: number;
  height: number;
  bgMusic?: string | null;
  bgMusicVolume?: number;
  youtube?: {
    title: string;
    description: string;
    tags: string[];
  };
  instagram?: {
    caption: string;
  };
  scenes: SceneData[];
}

const OUTLINE = "#18120E";
const BOX_COLORS = ["#6B5B3E", "#4A5D3F", "#5E3A3A", "#354963", "#6A4C93", "#2E6F73"];

const TONE_COLORS: Record<BadgeTone, string> = {
  danger: "#EF4444",
  success: "#4ADE80",
  gold: "#FBBF24",
  mana: "#C084FC",
  neutral: "#F8FAFC",
};

function renderMouth(pose: ExpressionPose, cx: number, cy: number): React.ReactNode {
  switch (pose) {
    case "smug":
      return (
        <path
          d={`M ${cx - 11} ${cy} Q ${cx} ${cy + 9} ${cx + 12} ${cy - 2}`}
          stroke={OUTLINE}
          strokeWidth={4}
          strokeLinecap="round"
          fill="none"
        />
      );
    case "angry":
      return (
        <path
          d={`M ${cx - 12} ${cy + 5} Q ${cx} ${cy - 5} ${cx + 12} ${cy + 5}`}
          stroke={OUTLINE}
          strokeWidth={4}
          strokeLinecap="round"
          fill="none"
        />
      );
    case "scared":
      return (
        <ellipse
          cx={cx}
          cy={cy + 3}
          rx={7}
          ry={9}
          stroke={OUTLINE}
          strokeWidth={3.5}
          fill="#18120E"
        />
      );
    case "sick":
      return (
        <path
          d={`M ${cx - 12} ${cy + 2} Q ${cx - 6} ${cy - 4} ${cx} ${cy + 2} Q ${cx + 6} ${cy + 8} ${cx + 12} ${cy + 2}`}
          stroke={OUTLINE}
          strokeWidth={3.5}
          strokeLinecap="round"
          fill="none"
        />
      );
    case "knocked_out":
      return (
        <path
          d={`M ${cx - 10} ${cy + 2} Q ${cx - 4} ${cy - 3} ${cx} ${cy + 2} Q ${cx + 4} ${cy + 7} ${cx + 10} ${cy + 2}`}
          stroke={OUTLINE}
          strokeWidth={3.5}
          strokeLinecap="round"
          fill="none"
        />
      );
    case "surprised":
      return (
        <ellipse
          cx={cx}
          cy={cy + 4}
          rx={9}
          ry={11}
          stroke={OUTLINE}
          strokeWidth={3.5}
          fill="#18120E"
        />
      );
    case "asleep":
      return (
        <circle cx={cx} cy={cy + 3} r={5} stroke={OUTLINE} strokeWidth={3} fill="#FDBA74" />
      );
    case "cocky":
      return (
        <path
          d={`M ${cx - 10} ${cy + 2} Q ${cx + 2} ${cy + 10} ${cx + 15} ${cy - 5}`}
          stroke={OUTLINE}
          strokeWidth={4}
          strokeLinecap="round"
          fill="none"
        />
      );
    case "worried":
      return (
        <path
          d={`M ${cx - 11} ${cy + 6} Q ${cx} ${cy - 2} ${cx + 11} ${cy + 6}`}
          stroke={OUTLINE}
          strokeWidth={3.5}
          strokeLinecap="round"
          fill="none"
        />
      );
    case "neutral":
    default:
      return (
        <line
          x1={cx - 11}
          y1={cy + 2}
          x2={cx + 11}
          y2={cy + 2}
          stroke={OUTLINE}
          strokeWidth={4}
          strokeLinecap="round"
        />
      );
  }
}

function renderEyes(
  pose: ExpressionPose,
  glowingPurpleEye: boolean,
  cx: number,
  cy: number
): React.ReactNode {
  if (pose === "knocked_out") {
    return (
      <g stroke={OUTLINE} strokeWidth={3.5} strokeLinecap="round">
        <line x1={cx - 19} y1={cy - 5} x2={cx - 9} y2={cy + 5} />
        <line x1={cx - 9} y1={cy - 5} x2={cx - 19} y2={cy + 5} />
        <line x1={cx + 9} y1={cy - 5} x2={cx + 19} y2={cy + 5} />
        <line x1={cx + 19} y1={cy - 5} x2={cx + 9} y2={cy + 5} />
      </g>
    );
  }

  if (pose === "asleep") {
    return (
      <g>
        <path d={`M ${cx - 21} ${cy} Q ${cx - 14} ${cy + 7} ${cx - 7} ${cy}`} stroke={OUTLINE} strokeWidth={3.5} strokeLinecap="round" fill="none" />
        <path d={`M ${cx + 7} ${cy} Q ${cx + 14} ${cy + 7} ${cx + 21} ${cy}`} stroke={OUTLINE} strokeWidth={3.5} strokeLinecap="round" fill="none" />
        <text x={cx + 34} y={cy - 24} fill="#F8FAFC" stroke={OUTLINE} strokeWidth={2} fontSize={22} fontWeight={900}>Z</text>
        <text x={cx + 50} y={cy - 44} fill="#C084FC" stroke={OUTLINE} strokeWidth={2} fontSize={26} fontWeight={900}>z</text>
      </g>
    );
  }

  if (pose === "surprised") {
    return (
      <g>
        <circle cx={cx - 14} cy={cy - 2} r={10.5} fill="#FFFFFF" stroke={OUTLINE} strokeWidth={3} />
        <circle cx={cx - 14} cy={cy - 2} r={3.5} fill={OUTLINE} />
        {glowingPurpleEye ? (
          <>
            <circle cx={cx + 14} cy={cy - 2} r={14} fill="#A855F7" opacity={0.4} />
            <circle cx={cx + 14} cy={cy - 2} r={10.5} fill="#F3E8FF" stroke="#9333EA" strokeWidth={3} />
            <circle cx={cx + 14} cy={cy - 2} r={4} fill="#6B21A8" />
          </>
        ) : (
          <>
            <circle cx={cx + 14} cy={cy - 2} r={10.5} fill="#FFFFFF" stroke={OUTLINE} strokeWidth={3} />
            <circle cx={cx + 14} cy={cy - 2} r={3.5} fill={OUTLINE} />
          </>
        )}
        <line x1={cx - 30} y1={cy - 22} x2={cx - 24} y2={cy - 14} stroke="#FACC15" strokeWidth={4} strokeLinecap="round" />
        <line x1={cx + 30} y1={cy - 22} x2={cx + 24} y2={cy - 14} stroke="#FACC15" strokeWidth={4} strokeLinecap="round" />
      </g>
    );
  }

  return (
    <g>
      {pose === "angry" ? (
        <g stroke={OUTLINE} strokeWidth={3.5} strokeLinecap="round">
          <line x1={cx - 22} y1={cy - 12} x2={cx - 8} y2={cy - 6} />
          <line x1={cx + 22} y1={cy - 12} x2={cx + 8} y2={cy - 6} />
        </g>
      ) : null}
      {pose === "worried" ? (
        <g stroke={OUTLINE} strokeWidth={3.2} strokeLinecap="round">
          <line x1={cx - 22} y1={cy - 8} x2={cx - 8} y2={cy - 13} />
          <line x1={cx + 22} y1={cy - 8} x2={cx + 8} y2={cy - 13} />
        </g>
      ) : null}
      {pose === "cocky" ? (
        <g stroke={OUTLINE} strokeWidth={3.5} strokeLinecap="round">
          <line x1={cx - 22} y1={cy - 11} x2={cx - 7} y2={cy - 9} />
          <line x1={cx + 7} y1={cy - 13} x2={cx + 22} y2={cy - 8} />
        </g>
      ) : null}
      <circle cx={cx - 14} cy={cy} r={4.5} fill={OUTLINE} />
      {glowingPurpleEye ? (
        <>
          <circle cx={cx + 14} cy={cy} r={14} fill="#A855F7" opacity={0.45} />
          <circle cx={cx + 14} cy={cy} r={6.5} fill="#F3E8FF" stroke="#9333EA" strokeWidth={2.5} />
        </>
      ) : (
        <circle cx={cx + 14} cy={cy} r={4.5} fill={OUTLINE} />
      )}
      {pose === "scared" || pose === "worried" ? (
        <path
          d={`M ${cx + 32} ${cy - 16} Q ${cx + 39} ${cy - 4} ${cx + 32} ${cy + 3} Q ${cx + 25} ${cy - 4} ${cx + 32} ${cy - 16} Z`}
          fill="#60A5FA"
          stroke={OUTLINE}
          strokeWidth={2.5}
        />
      ) : null}
    </g>
  );
}

export const StickCharacter: React.FC<{
  pose?: ExpressionPose;
  props?: StickProp[];
  tunicColor?: string;
  backpackCount?: number;
  walkPhase?: number;
  facing?: 1 | -1;
}> = ({
  pose = "neutral",
  props = [],
  tunicColor = "#786A54",
  backpackCount = 0,
  walkPhase = 0,
  facing = 1,
}) => {
  const isKnockedOut = pose === "knocked_out";
  const skinColor = pose === "sick" ? "#C6E48B" : "#F5E8C7";
  const hasHood = props.includes("necromancer_hood");
  const hasHeadband = props.includes("headband");
  const hasCrown = props.includes("crown");
  const hasStaff = props.includes("healer_staff");
  const hasSword = props.includes("sword");
  const hasDagger = props.includes("dagger");
  const hasPurpleEye = props.includes("glowing_purple_eye");
  const hasAura = props.includes("glowing_aura");

  const stride = Math.sin(walkPhase) * 16;
  const leftFootX = 132 + stride;
  const rightFootX = 168 - stride;

  return (
    <svg
      viewBox="0 0 300 360"
      style={{
        width: "100%",
        height: "100%",
        overflow: "visible",
        transform: `scaleX(${facing})`,
      }}
    >
      <ellipse cx="150" cy="336" rx="70" ry="12" fill="#000000" opacity={0.28} />

      {hasAura ? (
        <ellipse
          cx="150"
          cy="210"
          rx="85"
          ry="135"
          fill={hasPurpleEye ? "#A855F7" : "#86EFAC"}
          opacity={0.24}
        />
      ) : null}

      <g transform={isKnockedOut ? "translate(260, 185) rotate(90)" : undefined}>
        {/* Head-stacked supply crates (exact reference style) */}
        {backpackCount > 0 ? (
          <g>
            {Array.from({ length: Math.min(6, backpackCount) }).map((_, idx) => {
              const boxW = 62;
              const boxH = 54;
              const boxY = 14 - idx * 52;
              const boxX = 119 + (idx % 2 === 0 ? -2 : 2);
              return (
                <rect
                  key={idx}
                  x={boxX}
                  y={boxY}
                  width={boxW}
                  height={boxH}
                  rx={8}
                  fill={BOX_COLORS[idx % BOX_COLORS.length]}
                  stroke={OUTLINE}
                  strokeWidth={4}
                />
              );
            })}
          </g>
        ) : null}

        {/* Stick Legs with alternating white / skin feet */}
        <line
          x1="138"
          y1="262"
          x2={leftFootX}
          y2="324"
          stroke={skinColor}
          strokeWidth={10}
          strokeLinecap="round"
        />
        <line
          x1="138"
          y1="262"
          x2={leftFootX}
          y2="324"
          stroke={OUTLINE}
          strokeWidth={4}
          strokeLinecap="round"
        />
        <line
          x1="162"
          y1="262"
          x2={rightFootX}
          y2="324"
          stroke={skinColor}
          strokeWidth={10}
          strokeLinecap="round"
        />
        <line
          x1="162"
          y1="262"
          x2={rightFootX}
          y2="324"
          stroke={OUTLINE}
          strokeWidth={4}
          strokeLinecap="round"
        />
        <ellipse cx={leftFootX + 4} cy="326" rx="11" ry="6" fill="#FFFFFF" stroke={OUTLINE} strokeWidth={3} />
        <ellipse cx={rightFootX + 4} cy="326" rx="11" ry="6" fill={skinColor} stroke={OUTLINE} strokeWidth={3} />

        {/* Back Arm */}
        <line x1="124" y1="184" x2="96" y2="230" stroke={skinColor} strokeWidth={9} strokeLinecap="round" />
        <line x1="124" y1="184" x2="96" y2="230" stroke={OUTLINE} strokeWidth={4} strokeLinecap="round" />

        {/* Trapezoid Tunic + Trim */}
        <polygon
          points="120,168 180,168 194,264 106,264"
          fill={tunicColor}
          stroke={OUTLINE}
          strokeWidth={4}
          strokeLinejoin="round"
        />
        <line x1="110" y1="242" x2="190" y2="242" stroke={OUTLINE} strokeWidth={3} opacity={0.45} />
        <line x1="115" y1="205" x2="185" y2="205" stroke="#FFFFFF" strokeWidth={3} opacity={0.22} />

        {/* Front Arm */}
        <line x1="176" y1="182" x2="218" y2="210" stroke={skinColor} strokeWidth={9} strokeLinecap="round" />
        <line x1="176" y1="182" x2="218" y2="210" stroke={OUTLINE} strokeWidth={4} strokeLinecap="round" />

        {/* Props */}
        {hasStaff ? (
          <g>
            <line x1="230" y1="92" x2="210" y2="320" stroke="#78350F" strokeWidth={8} strokeLinecap="round" />
            <line x1="230" y1="92" x2="210" y2="320" stroke={OUTLINE} strokeWidth={3} strokeLinecap="round" />
            <circle
              cx="232"
              cy="80"
              r="16"
              fill={hasPurpleEye ? "#C084FC" : "#38BDF8"}
              stroke={OUTLINE}
              strokeWidth={4}
            />
          </g>
        ) : null}

        {hasSword ? (
          <g transform="translate(212, 146) rotate(28)">
            <polygon points="10,0 20,16 18,74 2,74 0,16" fill="#99F6E4" stroke={OUTLINE} strokeWidth={4} />
            <rect x="-4" y="74" width="28" height="8" rx="3" fill="#475569" stroke={OUTLINE} strokeWidth={3} />
            <rect x="6" y="82" width="8" height="20" rx="2" fill="#78350F" stroke={OUTLINE} strokeWidth={3} />
          </g>
        ) : null}

        {hasDagger ? (
          <g transform="translate(216, 178) rotate(35)">
            <polygon points="6,0 13,14 11,42 1,42 -1,14" fill="#E2E8F0" stroke={OUTLINE} strokeWidth={3.5} />
            <rect x="-3" y="42" width="18" height="6" rx="2" fill="#475569" stroke={OUTLINE} strokeWidth={3} />
          </g>
        ) : null}

        {/* Necromancer Hood */}
        {hasHood ? (
          <path
            d="M 98 134 C 96 68 128 48 154 48 C 190 48 206 78 202 136 L 186 164 L 110 164 Z"
            fill="#4C1D95"
            stroke={OUTLINE}
            strokeWidth={4}
            strokeLinejoin="round"
          />
        ) : null}

        {/* Circle Head */}
        <circle cx="150" cy="116" r="44" fill={skinColor} stroke={OUTLINE} strokeWidth={4} />

        {/* Hair / Headband */}
        {hasHeadband ? (
          <g>
            <path d="M 108 102 C 114 70 186 70 192 102 Z" fill="#4A3525" stroke={OUTLINE} strokeWidth={4} />
            <rect x="106" y="96" width="88" height="12" rx="4" fill="#FACC15" stroke={OUTLINE} strokeWidth={3.5} />
            <polygon points="106,102 82,94 94,108 78,118 106,108" fill="#FACC15" stroke={OUTLINE} strokeWidth={3.5} />
          </g>
        ) : null}

        {/* Crown */}
        {hasCrown ? (
          <polygon
            points="118,74 124,42 138,60 150,36 162,60 176,42 182,74"
            fill="#3B2F4A"
            stroke={OUTLINE}
            strokeWidth={4}
            strokeLinejoin="round"
          />
        ) : null}

        {renderEyes(pose, hasPurpleEye, 150, 114)}
        {renderMouth(pose, 150, 134)}
      </g>
    </svg>
  );
};

const MonsterSprite: React.FC<{ kind: MonsterKind; pose: ExpressionPose }> = ({
  kind,
  pose,
}) => {
  const knockedOut = pose === "knocked_out";
  const transform = knockedOut ? "translate(285, 195) rotate(90)" : undefined;

  if (kind === "colossus") {
    return (
      <svg viewBox="0 0 380 380" style={{ width: "100%", height: "100%", overflow: "visible" }}>
        <ellipse cx="190" cy="352" rx="130" ry="18" fill="#000" opacity={0.32} />
        <g transform={transform}>
          <rect x="122" y="294" width="44" height="54" rx="6" fill="#854D0E" stroke={OUTLINE} strokeWidth={4} />
          <rect x="214" y="294" width="44" height="54" rx="6" fill="#854D0E" stroke={OUTLINE} strokeWidth={4} />
          {/* Arms */}
          <path d="M 86 184 L 38 232 L 48 286" stroke="#713F12" strokeWidth={20} strokeLinecap="round" fill="none" />
          <path d="M 86 184 L 38 232 L 48 286" stroke={OUTLINE} strokeWidth={5} strokeLinecap="round" fill="none" />
          <path d="M 294 184 L 342 232 L 332 286" stroke="#713F12" strokeWidth={20} strokeLinecap="round" fill="none" />
          <path d="M 294 184 L 342 232 L 332 286" stroke={OUTLINE} strokeWidth={5} strokeLinecap="round" fill="none" />
          {/* Bell body */}
          <path
            d="M 86 286 C 86 120 132 76 190 76 C 248 76 294 120 294 286 Z"
            fill="#C07D2D"
            stroke={OUTLINE}
            strokeWidth={5}
          />
          <rect x="74" y="280" width="232" height="22" rx="6" fill="#A16207" stroke={OUTLINE} strokeWidth={4} />
          {knockedOut ? (
            <g stroke={OUTLINE} strokeWidth={5} strokeLinecap="round">
              <line x1="142" y1="168" x2="164" y2="190" />
              <line x1="164" y1="168" x2="142" y2="190" />
              <line x1="216" y1="168" x2="238" y2="190" />
              <line x1="238" y1="168" x2="216" y2="190" />
            </g>
          ) : (
            <>
              <circle cx="154" cy="180" r="15" fill="#FEF08A" stroke={OUTLINE} strokeWidth={4} />
              <circle cx="226" cy="180" r="15" fill="#FEF08A" stroke={OUTLINE} strokeWidth={4} />
            </>
          )}
        </g>
      </svg>
    );
  }

  if (kind === "wolf") {
    return (
      <svg viewBox="0 0 320 240" style={{ width: "100%", height: "100%", overflow: "visible" }}>
        <ellipse cx="160" cy="212" rx="95" ry="12" fill="#000" opacity={0.3} />
        <g transform={knockedOut ? "translate(260, 120) rotate(90)" : undefined}>
          <path d="M 238 148 Q 282 146 294 176" stroke="#475569" strokeWidth={14} strokeLinecap="round" fill="none" />
          <path d="M 238 148 Q 282 146 294 176" stroke={OUTLINE} strokeWidth={4} strokeLinecap="round" fill="none" />
          <line x1="106" y1="176" x2="102" y2="210" stroke={OUTLINE} strokeWidth={8} strokeLinecap="round" />
          <line x1="134" y1="176" x2="132" y2="210" stroke={OUTLINE} strokeWidth={8} strokeLinecap="round" />
          <line x1="192" y1="176" x2="194" y2="210" stroke={OUTLINE} strokeWidth={8} strokeLinecap="round" />
          <line x1="220" y1="176" x2="224" y2="210" stroke={OUTLINE} strokeWidth={8} strokeLinecap="round" />
          <ellipse cx="166" cy="148" rx="76" ry="42" fill="#64748B" stroke={OUTLINE} strokeWidth={4} />
          {/* Spikes */}
          <polygon points="130,108 140,88 150,108" fill="#334155" stroke={OUTLINE} strokeWidth={3} />
          <polygon points="154,106 164,86 174,106" fill="#334155" stroke={OUTLINE} strokeWidth={3} />
          <polygon points="178,108 188,88 198,108" fill="#334155" stroke={OUTLINE} strokeWidth={3} />
          {/* Horn & Snout */}
          <polygon points="84,126 70,74 106,120" fill="#CBD5E1" stroke={OUTLINE} strokeWidth={4} />
          <polygon points="48,144 98,120 118,162 56,166" fill="#475569" stroke={OUTLINE} strokeWidth={4} />
          <circle cx="88" cy="140" r="6" fill="#EF4444" stroke={OUTLINE} strokeWidth={2.5} />
        </g>
      </svg>
    );
  }

  if (kind === "skeleton") {
    return (
      <svg viewBox="0 0 280 340" style={{ width: "100%", height: "100%", overflow: "visible" }}>
        <ellipse cx="140" cy="320" rx="64" ry="12" fill="#000" opacity={0.3} />
        <g transform={transform}>
          <line x1="126" y1="244" x2="118" y2="310" stroke="#E2E8F0" strokeWidth={9} strokeLinecap="round" />
          <line x1="154" y1="244" x2="162" y2="310" stroke="#E2E8F0" strokeWidth={9} strokeLinecap="round" />
          <line x1="126" y1="244" x2="118" y2="310" stroke={OUTLINE} strokeWidth={3.5} strokeLinecap="round" />
          <line x1="154" y1="244" x2="162" y2="310" stroke={OUTLINE} strokeWidth={3.5} strokeLinecap="round" />
          <rect x="112" y="160" width="56" height="86" rx="14" fill="#94A3B8" stroke={OUTLINE} strokeWidth={4} />
          <circle cx="140" cy="110" r="40" fill="#F8FAFC" stroke={OUTLINE} strokeWidth={4} />
          <circle cx="126" cy="108" r="8" fill="#18120E" />
          <circle cx="154" cy="108" r="8" fill="#18120E" />
          <circle cx="126" cy="108" r="3.5" fill="#C084FC" />
          <circle cx="154" cy="108" r="3.5" fill="#C084FC" />
          <rect x="124" y="130" width="32" height="12" rx="3" fill="#FFFFFF" stroke={OUTLINE} strokeWidth={3} />
        </g>
      </svg>
    );
  }

  // wyvern / demon_king / archon
  const bodyColor =
    kind === "demon_king" ? "#991B1B" : kind === "archon" ? "#FACC15" : "#60A5FA";
  const eyeColor = kind === "demon_king" ? "#F87171" : kind === "archon" ? "#FFFFFF" : "#C084FC";
  return (
    <svg viewBox="0 0 380 360" style={{ width: "100%", height: "100%", overflow: "visible" }}>
      <ellipse cx="190" cy="336" rx="115" ry="16" fill="#000" opacity={0.34} />
      <g transform={transform}>
        <path d="M 155 156 L 34 52 L 64 162 L 136 196 Z" fill={bodyColor} stroke={OUTLINE} strokeWidth={4} />
        <path d="M 225 156 L 346 52 L 316 162 L 244 196 Z" fill={bodyColor} stroke={OUTLINE} strokeWidth={4} />
        <ellipse cx="190" cy="236" rx="68" ry="82" fill={bodyColor} stroke={OUTLINE} strokeWidth={4} />
        <polygon points="146,84 114,28 166,70" fill="#E2E8F0" stroke={OUTLINE} strokeWidth={4} />
        <polygon points="234,84 266,28 214,70" fill="#E2E8F0" stroke={OUTLINE} strokeWidth={4} />
        <rect x="130" y="72" width="120" height="92" rx="32" fill={bodyColor} stroke={OUTLINE} strokeWidth={4} />
        {knockedOut ? (
          <g stroke={OUTLINE} strokeWidth={4} strokeLinecap="round">
            <line x1="152" y1="104" x2="168" y2="120" />
            <line x1="168" y1="104" x2="152" y2="120" />
            <line x1="212" y1="104" x2="228" y2="120" />
            <line x1="228" y1="104" x2="212" y2="120" />
          </g>
        ) : (
          <>
            <circle cx="164" cy="114" r="10" fill={eyeColor} stroke={OUTLINE} strokeWidth={3} />
            <circle cx="216" cy="114" r="10" fill={eyeColor} stroke={OUTLINE} strokeWidth={3} />
          </>
        )}
      </g>
    </svg>
  );
};

const LootItemIcon: React.FC<{ item: LootItemKind; size?: number }> = ({ item, size = 92 }) => {
  const style = { width: size, height: size };
  if (item === "core") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <polygon points="50,8 88,50 50,92 12,50" fill="#A855F7" stroke={OUTLINE} strokeWidth={5} />
        <polygon points="50,24 72,50 50,76 28,50" fill="#E9D5FF" />
      </svg>
    );
  }
  if (item === "crown") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <polygon points="14,78 18,30 38,54 50,22 62,54 82,30 86,78" fill="#FACC15" stroke={OUTLINE} strokeWidth={5} />
      </svg>
    );
  }
  if (item === "sword") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <g transform="rotate(30 50 50)">
          <polygon points="50,8 60,24 57,68 43,68 40,24" fill="#99F6E4" stroke={OUTLINE} strokeWidth={4} />
          <rect x="34" y="68" width="32" height="8" rx="3" fill="#FACC15" stroke={OUTLINE} strokeWidth={3.5} />
          <rect x="45" y="76" width="10" height="16" rx="2" fill="#78350F" stroke={OUTLINE} strokeWidth={3.5} />
        </g>
      </svg>
    );
  }
  if (item === "key") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <circle cx="34" cy="50" r="18" fill="#FACC15" stroke={OUTLINE} strokeWidth={4} />
        <circle cx="34" cy="50" r="7" fill="#18120E" />
        <rect x="52" y="45" width="34" height="10" rx="3" fill="#FACC15" stroke={OUTLINE} strokeWidth={4} />
        <rect x="70" y="55" width="8" height="12" fill="#FACC15" stroke={OUTLINE} strokeWidth={3} />
      </svg>
    );
  }
  if (item === "broom") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <line x1="20" y1="84" x2="78" y2="16" stroke="#92400E" strokeWidth={8} strokeLinecap="round" />
        <line x1="20" y1="84" x2="78" y2="16" stroke={OUTLINE} strokeWidth={3} strokeLinecap="round" />
        <polygon points="10,72 34,94 46,74 28,58" fill="#FACC15" stroke={OUTLINE} strokeWidth={4} />
      </svg>
    );
  }
  if (item === "tome") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <rect x="18" y="22" width="64" height="58" rx="8" fill="#6D28D9" stroke={OUTLINE} strokeWidth={4} />
        <line x1="50" y1="24" x2="50" y2="78" stroke="#F8FAFC" strokeWidth={4} />
        <circle cx="34" cy="48" r="7" fill="#FACC15" />
        <circle cx="66" cy="48" r="7" fill="#38BDF8" />
      </svg>
    );
  }
  if (item === "scroll") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <rect x="24" y="26" width="52" height="48" rx="6" fill="#FEF3C7" stroke={OUTLINE} strokeWidth={4} />
        <rect x="18" y="20" width="64" height="10" rx="5" fill="#D97706" stroke={OUTLINE} strokeWidth={3.5} />
        <rect x="18" y="70" width="64" height="10" rx="5" fill="#D97706" stroke={OUTLINE} strokeWidth={3.5} />
        <line x1="34" y1="44" x2="66" y2="44" stroke="#DC2626" strokeWidth={4} strokeLinecap="round" />
        <line x1="34" y1="56" x2="58" y2="56" stroke="#DC2626" strokeWidth={4} strokeLinecap="round" />
      </svg>
    );
  }
  if (item === "shards") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <polygon points="34,18 48,46 36,80 20,48" fill="#4ADE80" stroke={OUTLINE} strokeWidth={4} />
        <polygon points="66,22 82,52 64,84 50,52" fill="#38BDF8" stroke={OUTLINE} strokeWidth={4} />
      </svg>
    );
  }
  if (item === "mystery") {
    return (
      <svg viewBox="0 0 100 100" style={style}>
        <rect x="16" y="22" width="68" height="62" rx="14" fill="#1E1B4B" stroke="#FACC15" strokeWidth={5} />
        <text x="50" y="68" textAnchor="middle" fill="#FACC15" stroke={OUTLINE} strokeWidth={2} fontSize="46" fontWeight="900">?</text>
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 100 100" style={style}>
      <circle cx="50" cy="56" r="28" fill="none" stroke="#CBD5E1" strokeWidth={12} />
      <circle cx="50" cy="56" r="28" fill="none" stroke={OUTLINE} strokeWidth={4} />
      <polygon points="50,12 66,28 50,42 34,28" fill="#38BDF8" stroke={OUTLINE} strokeWidth={4} />
    </svg>
  );
};

const CompanionSprite: React.FC<{ kind: CompanionKind; bobPhase: number }> = ({
  kind,
  bobPhase,
}) => {
  const dy = Math.sin(bobPhase) * 10;
  if (kind === "soul_cat") {
    return (
      <svg viewBox="0 0 120 120" style={{ width: "100%", height: "100%", transform: `translateY(${dy}px)` }}>
        <ellipse cx="60" cy="68" rx="34" ry="30" fill="#FACC15" opacity={0.26} />
        <polygon points="34,42 28,16 50,32" fill="#FDE047" stroke={OUTLINE} strokeWidth={4} />
        <polygon points="86,42 92,16 70,32" fill="#FDE047" stroke={OUTLINE} strokeWidth={4} />
        <circle cx="60" cy="58" r="26" fill="#FDE047" stroke={OUTLINE} strokeWidth={4} />
        <circle cx="50" cy="54" r="4" fill={OUTLINE} />
        <circle cx="70" cy="54" r="4" fill={OUTLINE} />
        <path d="M 54 64 Q 60 69 66 64" stroke={OUTLINE} strokeWidth={3} fill="none" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 140 120" style={{ width: "100%", height: "100%", transform: `translateY(${dy}px)` }}>
      <ellipse cx="70" cy="64" rx="44" ry="34" fill="#A855F7" opacity={0.22} />
      <path d="M 50 56 L 14 26 L 26 68 Z" fill="#7E22CE" stroke={OUTLINE} strokeWidth={4} />
      <path d="M 90 56 L 126 26 L 114 68 Z" fill="#7E22CE" stroke={OUTLINE} strokeWidth={4} />
      <ellipse cx="70" cy="66" rx="26" ry="22" fill="#60A5FA" stroke={OUTLINE} strokeWidth={4} />
      <polygon points="56,36 46,14 66,30" fill="#E2E8F0" stroke={OUTLINE} strokeWidth={3.5} />
      <polygon points="84,36 94,14 74,30" fill="#E2E8F0" stroke={OUTLINE} strokeWidth={3.5} />
      <circle cx="70" cy="48" r="20" fill="#60A5FA" stroke={OUTLINE} strokeWidth={4} />
      <circle cx="62" cy="46" r="4.5" fill="#C084FC" stroke={OUTLINE} strokeWidth={2} />
      <circle cx="78" cy="46" r="4.5" fill="#C084FC" stroke={OUTLINE} strokeWidth={2} />
    </svg>
  );
};

const StageBackdrop: React.FC<{
  theme: BackgroundTheme;
  blackoutEyesColor?: "gold" | "purple";
}> = ({ theme, blackoutEyesColor = "purple" }) => {
  if (theme === "blackout") {
    const eyeFill = blackoutEyesColor === "gold" ? "#FEF08A" : "#C084FC";
    const glowFill = blackoutEyesColor === "gold" ? "rgba(250,204,21,0.22)" : "rgba(168,85,247,0.26)";
    return (
      <svg viewBox="0 0 1080 1920" style={{ width: "100%", height: "100%" }}>
        <rect width="1080" height="1920" fill="#050507" />
        <ellipse cx="360" cy="860" rx="155" ry="72" fill={glowFill} />
        <ellipse cx="720" cy="860" rx="155" ry="72" fill={glowFill} />
        <ellipse cx="360" cy="860" rx="86" ry="32" fill={eyeFill} />
        <ellipse cx="720" cy="860" rx="86" ry="32" fill={eyeFill} />
      </svg>
    );
  }

  if (theme === "dungeon") {
    return (
      <Img
        src={staticFile("assets/bg_dungeon.svg")}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
    );
  }

  if (theme === "capital") {
    return (
      <div style={{ position: "relative", width: "100%", height: "100%" }}>
        <Img
          src={staticFile("assets/bg_castle.svg")}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
        {/* Subtle stone cobblestone overlay along the plaza */}
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
          <rect x={0} y={1420} width={1080} height={500} fill="#18181B" opacity={0.45} />
          {[140, 340, 540, 740, 940].map((x) => (
            <line key={x} x1={x} y1={1420} x2={x + (x - 540) * 0.25} y2={1920} stroke="#09090B" strokeWidth={4} opacity={0.5} />
          ))}
        </svg>
      </div>
    );
  }

  if (theme === "graveyard") {
    return (
      <div style={{ position: "relative", width: "100%", height: "100%" }}>
        <Img
          src={staticFile("assets/bg_forest.svg")}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
          <rect width="1080" height="1920" fill="#1E1B4B" opacity={0.55} />
          <circle cx="820" cy="300" r="105" fill="#E0E7FF" opacity={0.22} />
          <circle cx="820" cy="300" r="76" fill="#EEF2FF" opacity={0.85} />
          {/* Iron gate & tombstones */}
          <path d="M 110 1420 V 1260 C 110 1200 190 1200 190 1260 V 1420 Z" fill="#334155" stroke={OUTLINE} strokeWidth={5} />
          <path d="M 860 1420 V 1240 L 910 1210 L 960 1240 V 1420 Z" fill="#334155" stroke={OUTLINE} strokeWidth={5} />
          <line x1="885" y1="1290" x2="935" y2="1290" stroke={OUTLINE} strokeWidth={5} />
          <rect x={0} y={1410} width={1080} height={510} fill="#111827" stroke={OUTLINE} strokeWidth={5} />
          <ellipse cx="540" cy="1420" rx="520" ry="48" fill="#7E22CE" opacity={0.18} />
        </svg>
      </div>
    );
  }

  if (theme === "arena") {
    return (
      <svg viewBox="0 0 1080 1920" style={{ width: "100%", height: "100%" }}>
        <defs>
          <linearGradient id="arenaSky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#1E293B" />
            <stop offset="0.55" stopColor="#334155" />
            <stop offset="1" stopColor="#475569" />
          </linearGradient>
        </defs>
        <rect width="1080" height="1920" fill="url(#arenaSky)" />
        {/* Tiered Coliseum Stands & Stone Arches */}
        <rect x={0} y={640} width={1080} height={760} fill="#3F3F46" stroke={OUTLINE} strokeWidth={5} />
        <rect x={0} y={760} width={1080} height={24} fill="#71717A" stroke={OUTLINE} strokeWidth={3} />
        {[60, 260, 460, 660, 860].map((x) => (
          <g key={x}>
            <path
              d={`M ${x} 1380 V 960 C ${x} 860 ${x + 160} 860 ${x + 160} 960 V 1380 Z`}
              fill="#18181B"
              stroke={OUTLINE}
              strokeWidth={5}
            />
            <polygon
              points={`${x + 40},660 ${x + 120},660 ${x + 120},820 ${x + 80},850 ${x + 40},820`}
              fill="#991B1B"
              stroke={OUTLINE}
              strokeWidth={4}
            />
          </g>
        ))}
        {/* Battle Sand Ring Floor */}
        <rect x={0} y={1380} width={1080} height={540} fill="#B48A5A" stroke={OUTLINE} strokeWidth={5} />
        <ellipse cx="540" cy="1560" rx="460" ry="75" fill="#9A7245" opacity={0.65} />
      </svg>
    );
  }

  if (theme === "tavern_hall") {
    return (
      <svg viewBox="0 0 1080 1920" style={{ width: "100%", height: "100%" }}>
        <rect width="1080" height="1920" fill="#3B2314" />
        {[120, 340, 560, 780, 960].map((x) => (
          <rect key={x} x={x} y={0} width={36} height={1380} fill="#2A170C" stroke={OUTLINE} strokeWidth={4} />
        ))}
        {/* Hanging lantern & wall sconces */}
        <circle cx="240" cy="520" r="95" fill="#F59E0B" opacity={0.22} />
        <rect x="224" y="480" width="32" height="58" rx="6" fill="#FDE047" stroke={OUTLINE} strokeWidth={4} />
        <circle cx="840" cy="520" r="95" fill="#F59E0B" opacity={0.22} />
        <rect x="824" y="480" width="32" height="58" rx="6" fill="#FDE047" stroke={OUTLINE} strokeWidth={4} />
        <rect x={0} y={1380} width={1080} height={540} fill="#5C361E" stroke={OUTLINE} strokeWidth={5} />
        <rect x={90} y={1310} width={900} height={74} rx={10} fill="#784626" stroke={OUTLINE} strokeWidth={5} />
      </svg>
    );
  }

  if (theme === "town_street") {
    return (
      <svg viewBox="0 0 1080 1920" style={{ width: "100%", height: "100%" }}>
        <rect width="1080" height="1920" fill="#B68B59" />
        <circle cx="820" cy="300" r="88" fill="#FEF08A" opacity={0.75} />
        {/* Cottages */}
        <rect x="40" y="920" width="280" height="460" fill="#D6C29F" stroke={OUTLINE} strokeWidth={5} />
        <polygon points="10,920 180,760 350,920" fill="#7C2D12" stroke={OUTLINE} strokeWidth={5} />
        <rect x="740" y="880" width="300" height="500" fill="#D6C29F" stroke={OUTLINE} strokeWidth={5} />
        <polygon points="710,880 890,710 1070,880" fill="#7C2D12" stroke={OUTLINE} strokeWidth={5} />
        {/* Pennant line */}
        <line x1="0" y1="620" x2="1080" y2="620" stroke={OUTLINE} strokeWidth={4} />
        {[120, 260, 400, 540, 680, 820, 960].map((x, idx) => (
          <polygon
            key={x}
            points={`${x - 36},620 ${x + 36},620 ${x},685`}
            fill={["#EF4444", "#FACC15", "#38BDF8", "#A855F7"][idx % 4]}
            stroke={OUTLINE}
            strokeWidth={3.5}
          />
        ))}
        <rect x={0} y={1380} width={1080} height={540} fill="#785A3C" stroke={OUTLINE} strokeWidth={5} />
      </svg>
    );
  }

  if (theme === "cavern_glow") {
    return (
      <svg viewBox="0 0 1080 1920" style={{ width: "100%", height: "100%" }}>
        <defs>
          <linearGradient id="cavSky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#090D16" />
            <stop offset="0.6" stopColor="#1E293B" />
            <stop offset="1" stopColor="#0F172A" />
          </linearGradient>
        </defs>
        <rect width="1080" height="1920" fill="url(#cavSky)" />
        <polygon points="180,0 240,260 310,0" fill="#334155" stroke={OUTLINE} strokeWidth={4} />
        <polygon points="720,0 790,300 860,0" fill="#334155" stroke={OUTLINE} strokeWidth={4} />
        <polygon points="80,1380 140,1080 210,1380" fill="#38BDF8" opacity={0.75} stroke={OUTLINE} strokeWidth={4} />
        <polygon points="850,1380 920,1020 990,1380" fill="#A855F7" opacity={0.75} stroke={OUTLINE} strokeWidth={4} />
        <ellipse cx="540" cy="1380" rx="460" ry="70" fill="#38BDF8" opacity={0.14} />
        <rect x={0} y={1380} width={1080} height={540} fill="#1E293B" stroke={OUTLINE} strokeWidth={5} />
      </svg>
    );
  }

  // Default: rugged desert canyon with layered mesas & drifting haze
  return (
    <svg viewBox="0 0 1080 1920" style={{ width: "100%", height: "100%" }}>
      <defs>
        <linearGradient id="bg-canyon" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#7C2D12" />
          <stop offset="0.55" stopColor="#C2783C" />
          <stop offset="1" stopColor="#E4AE6A" />
        </linearGradient>
      </defs>
      <rect width="1080" height="1920" fill="url(#bg-canyon)" />
      <circle cx="820" cy="360" r="95" fill="#FEF08A" opacity={0.28} />
      <polygon points="120,1380 540,700 960,1380" fill="#7C4622" />
      <polygon points="0,340 140,260 260,540 320,1380 0,1380" fill="#9E5329" stroke={OUTLINE} strokeWidth={5} />
      <polygon points="1080,360 940,275 820,560 760,1380 1080,1380" fill="#9E5329" stroke={OUTLINE} strokeWidth={5} />
      <path d="M 110 620 L 136 620 L 144 652 L 102 652 Z" fill="#D97706" stroke={OUTLINE} strokeWidth={3} />
      <path d="M 944 760 L 970 760 L 978 792 L 936 792 Z" fill="#D97706" stroke={OUTLINE} strokeWidth={3} />
      <rect x={0} y={1380} width={1080} height={540} fill="#8B542C" stroke={OUTLINE} strokeWidth={5} />
    </svg>
  );
};

const SceneView: React.FC<{ scene: SceneData }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const activeBeat =
    scene.beats.find((b) => frame >= b.startFrame && frame < b.endFrame) ??
    scene.beats[scene.beats.length - 1];
  const beatFrame = activeBeat ? Math.max(0, frame - activeBeat.startFrame) : frame;
  const beatDur = activeBeat
    ? Math.max(15, activeBeat.endFrame - activeBeat.startFrame)
    : scene.durationInFrames;

  const action = activeBeat?.action ?? "idle_bob";
  let stageScale = 1.0;
  let heroX = 0;
  let heroY = 0;
  let heroRot = 0;
  let enemyX = 0;
  let walkPhase = 0;

  if (action === "walk_waddle") {
    walkPhase = beatFrame * 0.42;
    heroY = -Math.abs(Math.sin(beatFrame * 0.42)) * 12;
    heroRot = Math.sin(beatFrame * 0.42) * 3.5;
  } else if (action === "lunge") {
    const wave = Math.sin(Math.min(1, beatFrame / Math.min(20, beatDur)) * Math.PI);
    heroX = wave * 95;
    heroRot = wave * 6;
  } else if (action === "knockback") {
    heroX = interpolate(beatFrame, [0, 12, beatDur], [0, -85, -60], {
      extrapolateRight: "clamp",
    });
    heroRot = -6;
    enemyX = Math.sin(beatFrame * 1.4) * 8;
  } else if (action === "camera_zoom") {
    stageScale = interpolate(beatFrame, [0, beatDur], [1.0, 1.12], {
      extrapolateRight: "clamp",
    });
  } else if (action === "stat_popup") {
    const pop = spring({ frame: beatFrame, fps, config: { damping: 12, stiffness: 200 } });
    stageScale = interpolate(pop, [0, 1], [1.0, 1.05]);
    heroY = -Math.abs(Math.sin(beatFrame * 0.22)) * 12;
  } else {
    heroY = Math.sin(beatFrame * 0.16) * 5;
  }

  const activeCaption =
    scene.captions.find((c) => frame >= c.startFrame && frame < c.endFrame) ??
    scene.captions[scene.captions.length - 1];
  const captionPop = activeCaption
    ? spring({
        frame: Math.max(0, frame - activeCaption.startFrame),
        fps,
        config: { damping: 14, stiffness: 240 },
      })
    : 1;

  const calloutPop = spring({
    frame: beatFrame,
    fps,
    config: { damping: 11, stiffness: 220 },
  });

  const theme = scene.theme ?? "canyon";
  const shot = activeBeat?.shot ?? "wide";
  const beatIdx = activeBeat ? scene.beats.indexOf(activeBeat) : 0;
  const flipAt = Math.floor(beatDur * 0.62);
  const isEndPhase = beatFrame >= flipAt;
  const heroPose =
    isEndPhase && activeBeat?.endHeroPose
      ? activeBeat.endHeroPose
      : activeBeat?.heroPose ?? "neutral";
  const heroProps = activeBeat?.heroProps ?? ["healer_staff"];
  const backpackCount = activeBeat?.backpackCount ?? 0;
  const enemyKind = activeBeat?.enemyKind ?? null;
  const enemyPose = activeBeat?.enemyPose ?? "angry";
  const crowd = activeBeat?.crowd ?? [];
  const bossHud = activeBeat?.bossHud ?? null;
  const isBlackout = theme === "blackout";
  const endFlipBump =
    isEndPhase && (activeBeat?.endHeroPose || activeBeat?.endCrowdPose)
      ? spring({
          frame: Math.max(0, beatFrame - flipAt),
          fps,
          config: { damping: 10, stiffness: 260 },
        })
      : 1;
  const endFlipScale =
    isEndPhase && (activeBeat?.endHeroPose || activeBeat?.endCrowdPose)
      ? interpolate(endFlipBump, [0, 1], [1.14, 1.0])
      : 1;
  const popItemScale =
    activeBeat?.popItem && beatIdx === 0
      ? spring({ frame: beatFrame, fps, config: { damping: 10, stiffness: 250 } })
      : 1;
  const shotScale = shot === "closeup" ? 1.62 : shot === "item_focus" ? 1.12 : 1.0;
  const shotTranslateY = shot === "closeup" ? -120 : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#050507",
        fontFamily: "'Arial Black', Impact, 'Segoe UI Black', sans-serif",
      }}
    >
      {/* Background */}
      <AbsoluteFill style={{ transform: `scale(${stageScale * (shot === "closeup" ? 1.15 : 1)})` }}>
        <StageBackdrop
          theme={theme}
          blackoutEyesColor={activeBeat?.blackoutEyesColor}
        />
      </AbsoluteFill>

      {/* Spotlight Vignette */}
      {shot === "spotlight" && !isBlackout ? (
        <AbsoluteFill
          style={{
            background:
              "radial-gradient(circle at 50% 52%, rgba(0,0,0,0) 24%, rgba(0,0,0,0.78) 68%)",
            zIndex: 17,
          }}
        />
      ) : null}

      {/* Voiceover + Micro-SFX + End-of-Frame Flip Pop */}
      {scene.audio ? <Audio src={staticFile(scene.audio)} volume={1} /> : null}
      {scene.beats.map((beat, idx) => {
        const dur = Math.max(15, beat.endFrame - beat.startFrame);
        const flipOffset = beat.startFrame + Math.floor(dur * 0.62);
        return (
          <React.Fragment key={`${scene.id}-sfx-${idx}`}>
            {beat.sfx ? (
              <Sequence from={beat.startFrame} durationInFrames={dur}>
                <Audio
                  src={staticFile(`audio/${beat.sfx}.wav`)}
                  volume={beat.sfx === "whoosh" ? 0.42 : beat.sfx === "pop" ? 0.72 : 0.65}
                />
              </Sequence>
            ) : null}
            {beat.endHeroPose || beat.endCrowdPose ? (
              <Sequence from={flipOffset} durationInFrames={Math.max(12, beat.endFrame - flipOffset)}>
                <Audio src={staticFile("audio/pop.wav")} volume={0.72} />
              </Sequence>
            ) : null}
          </React.Fragment>
        );
      })}

      {/* Top-Left Tag (e.g. 100% or CP: 12) */}
      {activeBeat?.topLeftTag ? (
        <div
          style={{
            position: "absolute",
            top: 105,
            left: 48,
            color: "#4ADE80",
            fontSize: 48,
            fontWeight: 900,
            WebkitTextStroke: "3px #111111",
            textShadow: "0 4px 0 #111111",
            zIndex: 30,
          }}
        >
          {activeBeat.topLeftTag}
        </div>
      ) : null}

      {/* Top-Right Boss HP Bar */}
      {bossHud ? (
        <div
          style={{
            position: "absolute",
            top: 98,
            right: 44,
            width: 520,
            zIndex: 30,
          }}
        >
          <div
            style={{
              color: "#FFFFFF",
              fontSize: 24,
              fontWeight: 900,
              textAlign: "center",
              marginBottom: 8,
              WebkitTextStroke: "2px #111111",
              textShadow: "0 3px 0 #111111",
            }}
          >
            {bossHud.name}
          </div>
          <div
            style={{
              height: 22,
              borderRadius: 999,
              backgroundColor: "#18181B",
              border: "3px solid #F87171",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                width: `${Math.max(0, Math.min(100, bossHud.hpPercent))}%`,
                height: "100%",
                backgroundColor: "#EF4444",
              }}
            />
          </div>
        </div>
      ) : null}

      {/* Top-Center Location / Level Pill (Daydreaming Prodigy method) */}
      {activeBeat?.locationTag ? (
        <div
          style={{
            position: "absolute",
            top: bossHud ? 185 : 96,
            left: 48,
            right: 48,
            display: "flex",
            justifyContent: "center",
            zIndex: 31,
          }}
        >
          <div
            style={{
              backgroundColor: "rgba(15, 23, 42, 0.9)",
              border: "3px solid #F8FAFC",
              color: "#F8FAFC",
              borderRadius: 999,
              padding: "10px 30px",
              fontSize: 30,
              fontWeight: 900,
              letterSpacing: 1.2,
              textTransform: "uppercase",
              boxShadow: "0 5px 0 #111111",
            }}
          >
            {activeBeat.locationTag}
          </div>
        </div>
      ) : null}

      {/* Dual Stat / Power Comparison Card (Frame-1 Numerical Contrast) */}
      {activeBeat?.statCompare ? (
        <div
          style={{
            position: "absolute",
            top: activeBeat.callout ? 345 : 225,
            left: 44,
            right: 44,
            display: "flex",
            gap: 18,
            justifyContent: "center",
            alignItems: "stretch",
            zIndex: 31,
            transform: `scale(${interpolate(calloutPop, [0, 1], [0.88, 1])})`,
          }}
        >
          {[
            {
              title: activeBeat.statCompare.leftTitle,
              value: activeBeat.statCompare.leftValue,
              color: TONE_COLORS[activeBeat.statCompare.leftTone ?? "neutral"],
            },
            {
              title: activeBeat.statCompare.rightTitle,
              value: activeBeat.statCompare.rightValue,
              color: TONE_COLORS[activeBeat.statCompare.rightTone ?? "gold"],
            },
          ].map((card, i) => (
            <div
              key={i}
              style={{
                flex: 1,
                backgroundColor: "rgba(17, 24, 39, 0.92)",
                border: `4px solid ${card.color}`,
                borderRadius: 18,
                padding: "16px 18px",
                textAlign: "center",
                boxShadow: "0 6px 0 #111111",
              }}
            >
              <div style={{ color: "#CBD5E1", fontSize: 22, fontWeight: 900, textTransform: "uppercase" }}>
                {card.title}
              </div>
              <div
                style={{
                  color: card.color,
                  fontSize: 40,
                  fontWeight: 900,
                  marginTop: 6,
                  textTransform: "uppercase",
                  WebkitTextStroke: "2px #111111",
                }}
              >
                {card.value}
              </div>
            </div>
          ))}
        </div>
      ) : null}

      {/* Top Callout */}
      {activeBeat?.callout ? (
        <div
          style={{
            position: "absolute",
            top: isBlackout ? 430 : 250,
            left: 48,
            right: 48,
            display: "flex",
            justifyContent: "center",
            zIndex: 32,
          }}
        >
          {activeBeat.calloutStyle === "pill" ? (
            <div
              style={{
                transform: `scale(${interpolate(calloutPop, [0, 1], [0.85, 1])})`,
                backgroundColor: "#18181B",
                border: "3px solid #FACC15",
                color: "#FACC15",
                borderRadius: 12,
                padding: "12px 28px",
                fontSize: 38,
                fontWeight: 900,
              }}
            >
              {activeBeat.callout}
            </div>
          ) : (
            <div
              style={{
                transform: `scale(${interpolate(calloutPop, [0, 1], [0.75, 1])})`,
                color: TONE_COLORS[activeBeat.calloutTone ?? "gold"],
                fontSize: 66,
                fontWeight: 900,
                textAlign: "center",
                textTransform: "uppercase",
                WebkitTextStroke: "4px #111111",
                textShadow: "0 6px 0 #111111",
              }}
            >
              {activeBeat.callout}
            </div>
          )}
        </div>
      ) : null}

      {/* Stage Characters, Crowd, Loot Beam & Monsters (hidden on blackout eyes) */}
      {!isBlackout ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            transform: `translateY(${shotTranslateY}px) scale(${stageScale * shotScale})`,
            transformOrigin: "50% 62%",
            zIndex: 18,
          }}
        >
          {/* Crowd Row on Left */}
          {crowd.length > 0 && shot !== "closeup" && shot !== "item_focus" ? (
            <div
              style={{
                position: "absolute",
                left: 48,
                bottom: 505,
                display: "flex",
                gap: 0,
              }}
            >
              {crowd.map((member, idx) => {
                const crowdPose =
                  isEndPhase && activeBeat?.endCrowdPose
                    ? activeBeat.endCrowdPose
                    : member.pose ?? "neutral";
                const isKo = crowdPose === "knocked_out";
                const labelTop = (isKo ? 46 : -44) - (idx % 2) * 34;
                return (
                  <div
                    key={idx}
                    style={{ position: "relative", width: 155, height: 185, marginLeft: idx > 0 ? -24 : 0 }}
                  >
                    {member.label ? (
                      <div
                        style={{
                          position: "absolute",
                          top: labelTop,
                          left: "50%",
                          transform: "translateX(-50%)",
                          backgroundColor: "#18181B",
                          border: "2px solid #F8FAFC",
                          color: "#F8FAFC",
                          borderRadius: 8,
                          padding: "2px 8px",
                          fontSize: 18,
                          fontWeight: 900,
                          whiteSpace: "nowrap",
                          zIndex: 25 + (idx % 2),
                        }}
                      >
                        {member.label}
                      </div>
                    ) : null}
                    <StickCharacter
                      pose={crowdPose}
                      props={member.props ?? []}
                      tunicColor={member.tunicColor}
                      walkPhase={action === "walk_waddle" ? beatFrame * 0.4 + idx : 0}
                    />
                  </div>
                );
              })}
            </div>
          ) : null}

          {/* Pop-In Mystery / Item Prop (Centerpiece on item_focus, or beside Hero) */}
          {activeBeat?.popItem ? (
            <div
              style={{
                position: "absolute",
                left: shot === "item_focus" ? "50%" : "68%",
                bottom: shot === "item_focus" ? 640 : 760,
                transform: `translate(-50%, ${Math.sin(beatFrame * 0.2) * 8}px) scale(${interpolate(
                  popItemScale,
                  [0, 1],
                  [0.55, shot === "item_focus" ? 1.08 : 1.0]
                )})`,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                zIndex: 28,
              }}
            >
              {shot === "item_focus" ? (
                <div
                  style={{
                    position: "absolute",
                    width: 440,
                    height: 440,
                    top: -20,
                    borderRadius: "50%",
                    background:
                      "radial-gradient(circle, rgba(250,204,21,0.48) 0%, rgba(168,85,247,0.18) 55%, rgba(0,0,0,0) 75%)",
                    zIndex: -1,
                  }}
                />
              ) : null}
              {activeBeat.popMystery ? (
                <div
                  style={{
                    color: "#FACC15",
                    fontSize: shot === "item_focus" ? 78 : 44,
                    fontWeight: 900,
                    marginBottom: 8,
                    WebkitTextStroke: "3px #111111",
                    textShadow: "0 4px 0 #111111",
                  }}
                >
                  ???
                </div>
              ) : null}
              <LootItemIcon item={activeBeat.popItem} size={shot === "item_focus" ? 320 : 124} />
            </div>
          ) : null}

          {/* Loot Beam */}
          {activeBeat?.lootBeam ? (
            <div
              style={{
                position: "absolute",
                top: 0,
                bottom: 520,
                left: "68%",
                transform: "translateX(-50%)",
                width: 210,
                background:
                  "linear-gradient(180deg, rgba(56,189,248,0.08) 0%, rgba(56,189,248,0.52) 60%, rgba(96,165,250,0.85) 100%)",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "flex-start",
                paddingTop: 280,
                gap: 54,
                zIndex: 14,
              }}
            >
              <span
                style={{
                  color: "#FFFFFF",
                  fontSize: 64,
                  fontWeight: 900,
                  WebkitTextStroke: "4px #111111",
                  textShadow: "0 5px 0 #111111",
                }}
              >
                DING!
              </span>
              <div style={{ transform: `translateY(${Math.sin(beatFrame * 0.25) * 10}px)` }}>
                <LootItemIcon item={activeBeat.lootItem ?? "ring"} />
              </div>
            </div>
          ) : null}

          {/* Hero */}
          {shot !== "item_focus" ? (
            <div
              style={{
                position: "absolute",
                left:
                  shot === "closeup" || shot === "spotlight"
                    ? "50%"
                    : enemyKind || activeBeat?.lootBeam
                    ? "30%"
                    : crowd.length > 0
                    ? "62%"
                    : "50%",
                bottom: 500,
                width: 310,
                height: 375,
                transform: `translate(calc(-50% + ${heroX}px), ${heroY}px) rotate(${heroRot}deg) scale(${endFlipScale})`,
              }}
            >
              {activeBeat?.companion ? (
                <div
                  style={{
                    position: "absolute",
                    left: -95,
                    top: -10,
                    width: 120,
                    height: 110,
                    zIndex: 22,
                  }}
                >
                  <CompanionSprite kind={activeBeat.companion} bobPhase={beatFrame * 0.18} />
                </div>
              ) : null}
              {activeBeat?.levelTag ? (
                <div
                  style={{
                    position: "absolute",
                    top: -58,
                    left: "50%",
                    transform: "translateX(-50%)",
                    backgroundColor: "#18181B",
                    border: "3px solid #FACC15",
                    color: "#FACC15",
                    borderRadius: 10,
                    padding: "6px 20px",
                    fontSize: 32,
                    fontWeight: 900,
                    whiteSpace: "nowrap",
                  }}
                >
                  {activeBeat.levelTag}
                </div>
              ) : null}
              <StickCharacter
                pose={heroPose}
                props={heroProps}
                tunicColor={scene.tunicColor ?? "#786A54"}
                backpackCount={backpackCount}
                walkPhase={walkPhase}
              />
            </div>
          ) : null}

          {/* Speech Bubble */}
          {activeBeat?.speechBubble ? (
            <div
              style={{
                position: "absolute",
                top: 560,
                left: 64,
                right: 64,
                display: "flex",
                justifyContent: "center",
                zIndex: 29,
              }}
            >
              <div
                style={{
                  position: "relative",
                  backgroundColor: "#FFFFFF",
                  color: "#111827",
                  border: "5px solid #18120E",
                  borderRadius: 24,
                  padding: "16px 26px",
                  fontSize: 32,
                  fontWeight: 900,
                  maxWidth: 780,
                  textAlign: "center",
                  boxShadow: "0 6px 0 #18120E",
                }}
              >
                {activeBeat.speechBubble}
              </div>
            </div>
          ) : null}

          {/* Floating Side Note */}
          {activeBeat?.sideNote ? (
            <div
              style={{
                position: "absolute",
                right: 90,
                top: 690,
                color: "#FFFFFF",
                fontSize: 40,
                fontWeight: 900,
                WebkitTextStroke: "3px #111111",
                textShadow: "0 4px 0 #111111",
              }}
            >
              {activeBeat.sideNote}
            </div>
          ) : null}

          {/* Enemy / Monster */}
          {enemyKind && shot !== "closeup" && shot !== "item_focus" ? (
            <div
              style={{
                position: "absolute",
                right: enemyKind === "colossus" ? 30 : 60,
                bottom: 500,
                width: enemyKind === "colossus" ? 410 : 350,
                height: enemyKind === "colossus" ? 410 : 320,
                transform: `translateX(${enemyX}px)`,
              }}
            >
              <MonsterSprite kind={enemyKind} pose={enemyPose} />
            </div>
          ) : null}
        </div>
      ) : null}

      {/* Bottom Clean Uppercase Outlined Captions in Shorts Safe Zone */}
      {activeCaption ? (
        <div
          style={{
            position: "absolute",
            bottom: 310,
            left: 48,
            right: 48,
            display: "flex",
            justifyContent: "center",
            zIndex: 35,
          }}
        >
          <div
            style={{
              transform: `scale(${interpolate(captionPop, [0, 1], [0.9, 1])})`,
              textAlign: "center",
            }}
          >
            <span
              style={{
                color: "#FFFFFF",
                fontSize: 54,
                fontWeight: 900,
                lineHeight: 1.14,
                textTransform: "uppercase",
                WebkitTextStroke: "4px #111111",
                textShadow:
                  "-4px -4px 0 #111111, 4px -4px 0 #111111, -4px 4px 0 #111111, 4px 4px 0 #111111, 0 6px 0 #111111",
              }}
            >
              {activeCaption.text}
            </span>
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const RpgScene: React.FC<{ story: StoryData }> = ({ story }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#050507" }}>
      {story.bgMusic ? (
        <Audio
          src={staticFile(story.bgMusic)}
          loop
          volume={story.bgMusicVolume ?? 0.12}
        />
      ) : null}

      <Series>
        {story.scenes.map((scene) => (
          <Series.Sequence
            key={scene.id}
            durationInFrames={Math.max(30, scene.durationInFrames)}
          >
            <SceneView scene={scene} />
          </Series.Sequence>
        ))}
      </Series>
    </AbsoluteFill>
  );
};
