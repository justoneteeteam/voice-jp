import { useState, useRef, useEffect } from "react";

const CHARACTERS = [
  {
    id: 1, name: "ずんだもん", nameEn: "Zundamon", tag: "Sweet", badge: "🔥 人気",
    color: "#4ade80", bg: "linear-gradient(135deg,#052e16,#14532d)",
    accent: "#86efac", style: "あまあま (甘え)", speed: 0.9, pitch: 2,
    category: "popular", emoji: "🌿", desc: "元気・明るい・癒やし系",
    slow: false,
  },
  {
    id: 2, name: "ずんだもん", nameEn: "Zundamon Whisper", tag: "Whisper", badge: "🔥 人気",
    color: "#a3e635", bg: "linear-gradient(135deg,#1a2e05,#365314)",
    accent: "#d9f99d", style: "ささやき (囁き)", speed: 0.75, pitch: 1,
    category: "popular", emoji: "🍃", desc: "静か・落ち着いた・スロー",
    slow: true,
  },
  {
    id: 3, name: "四国めたん", nameEn: "Metan", tag: "Tsundere", badge: "🔥 人気",
    color: "#f472b6", bg: "linear-gradient(135deg,#2d0a1e,#500724)",
    accent: "#fbcfe8", style: "ツンデレ", speed: 1.0, pitch: 0,
    category: "popular", emoji: "⚡", desc: "気が強い・個性的",
    slow: false,
  },
  {
    id: 4, name: "四国めたん", nameEn: "Metan Sweet", tag: "Sweet", badge: "",
    color: "#e879f9", bg: "linear-gradient(135deg,#2e0a3d,#581c87)",
    accent: "#f0abfc", style: "あまあま", speed: 0.85, pitch: 2,
    category: "popular", emoji: "💜", desc: "甘え・優しい",
    slow: true,
  },
  {
    id: 5, name: "波音リツ", nameEn: "Ritsu", tag: "Narration", badge: "🎤 ナレーション",
    color: "#60a5fa", bg: "linear-gradient(135deg,#0c1a3d,#1e3a8a)",
    accent: "#bfdbfe", style: "クール", speed: 0.85, pitch: -1,
    category: "narration", emoji: "📢", desc: "落ち着いた実況・解説向け",
    slow: true,
  },
  {
    id: 6, name: "青山龍星", nameEn: "Ryuusei", tag: "Announcement", badge: "🎤 ナレーション",
    color: "#38bdf8", bg: "linear-gradient(135deg,#082f49,#0c4a6e)",
    accent: "#7dd3fc", style: "アナウンス", speed: 0.80, pitch: -2,
    category: "narration", emoji: "🎙️", desc: "男性ナレーション・深みある声",
    slow: true,
  },
  {
    id: 7, name: "春日部つむぎ", nameEn: "Tsumugi Crying", tag: "Crying", badge: "🎭 感情",
    color: "#a78bfa", bg: "linear-gradient(135deg,#1e0a3d,#3b0764)",
    accent: "#ddd6fe", style: "泣き", speed: 0.70, pitch: 3,
    category: "emotional", emoji: "😢", desc: "感情的・悲しみの表現",
    slow: true,
  },
  {
    id: 8, name: "春日部つむぎ", nameEn: "Tsumugi Angry", tag: "Angry", badge: "🎭 感情",
    color: "#f87171", bg: "linear-gradient(135deg,#3d0a0a,#7f1d1d)",
    accent: "#fecaca", style: "怒り", speed: 1.15, pitch: -1,
    category: "emotional", emoji: "😠", desc: "強い感情・怒り表現",
    slow: false,
  },
  {
    id: 9, name: "WhiteCUL", nameEn: "WhiteCUL Sad", tag: "Sad", badge: "🎭 感情",
    color: "#94a3b8", bg: "linear-gradient(135deg,#0f172a,#1e293b)",
    accent: "#e2e8f0", style: "悲しみ", speed: 0.72, pitch: -1,
    category: "emotional", emoji: "💧", desc: "切ない・哀愁・スロー",
    slow: true,
  },
];

const CATEGORIES = [
  { id: "all", label: "すべて", icon: "✦" },
  { id: "popular", label: "人気", icon: "🔥" },
  { id: "narration", label: "ナレーション", icon: "🎤" },
  { id: "emotional", label: "感情", icon: "🎭" },
];

function WaveformBars({ active, color }) {
  const heights = [3,5,8,12,7,10,5,9,14,6,11,4,8,13,5,7,10,4,9,6];
  return (
    <div style={{ display:"flex", alignItems:"center", gap:2, height:20 }}>
      {heights.map((h,i) => (
        <div key={i} style={{
          width: 2, height: active ? h : 3,
          background: color,
          borderRadius: 2,
          transition: `height 0.15s ease ${i * 0.03}s`,
          animation: active ? `wave-${i % 4} 0.6s ease-in-out ${i*0.05}s infinite alternate` : "none",
        }}/>
      ))}
    </div>
  );
}

function CaptchaModal({ onVerify, onClose }) {
  const [checked, setChecked] = useState(false);
  const [spinning, setSpinning] = useState(false);
  useEffect(() => {
    if (checked) {
      setSpinning(true);
      setTimeout(() => { setSpinning(false); onVerify(); }, 1200);
    }
  }, [checked]);
  return (
    <div style={{
      position:"fixed", inset:0, background:"rgba(0,0,0,0.7)", backdropFilter:"blur(8px)",
      display:"flex", alignItems:"center", justifyContent:"center", zIndex:100,
    }}>
      <div style={{
        background:"#0f172a", border:"1px solid #334155", borderRadius:20, padding:"2rem",
        width:340, boxShadow:"0 0 60px rgba(88,61,255,0.3)",
      }}>
        <div style={{ textAlign:"center", marginBottom:"1.5rem" }}>
          <div style={{ fontSize:"2rem", marginBottom:8 }}>🤖</div>
          <div style={{ color:"#f1f5f9", fontFamily:"'Zen Kaku Gothic New',sans-serif", fontSize:16, fontWeight:700 }}>ロボット確認</div>
          <div style={{ color:"#94a3b8", fontSize:12, marginTop:4 }}>ダウンロード前に確認が必要です</div>
        </div>
        <div style={{
          background:"#1e293b", border:"1px solid #475569", borderRadius:12,
          padding:"1rem 1.5rem", display:"flex", alignItems:"center", gap:16,
          cursor:"pointer", userSelect:"none",
        }} onClick={() => !checked && !spinning && setChecked(true)}>
          <div style={{
            width:24, height:24, borderRadius:4,
            border: checked ? "none" : "2px solid #64748b",
            background: checked ? "#583DFF" : "transparent",
            display:"flex", alignItems:"center", justifyContent:"center",
            transition:"all 0.2s", flexShrink:0,
          }}>
            {spinning ? (
              <div style={{ width:14,height:14,border:"2px solid #fff",borderTopColor:"transparent",borderRadius:"50%",animation:"spin 0.6s linear infinite" }}/>
            ) : checked ? (
              <svg width="14" height="14" viewBox="0 0 14 14"><path d="M2 7l3.5 3.5L12 3" stroke="#fff" strokeWidth="2" fill="none" strokeLinecap="round"/></svg>
            ) : null}
          </div>
          <div>
            <div style={{ color:"#f1f5f9", fontSize:14, fontWeight:600 }}>私はロボットではありません</div>
            <div style={{ color:"#64748b", fontSize:11, marginTop:2 }}>I'm not a robot</div>
          </div>
          <div style={{ marginLeft:"auto", textAlign:"right" }}>
            <div style={{ fontSize:20 }}>reCAPTCHA</div>
            <div style={{ color:"#475569", fontSize:9 }}>Privacy · Terms</div>
          </div>
        </div>
        <button onClick={onClose} style={{
          marginTop:"1rem", width:"100%", padding:"0.6rem", background:"transparent",
          border:"1px solid #334155", color:"#94a3b8", borderRadius:10, cursor:"pointer",
          fontSize:13,
        }}>キャンセル</button>
      </div>
    </div>
  );
}

export default function VoiceFlowTTS() {
  const [text, setText] = useState("");
  const [selectedChar, setSelectedChar] = useState(CHARACTERS[0]);
  const [activeCategory, setActiveCategory] = useState("all");
  const [slowMode, setSlowMode] = useState(false);
  const [step, setStep] = useState(1); // 1=input, 2=chars, 3=preview, 4=captcha, 5=done
  const [generating, setGenerating] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [showCaptcha, setShowCaptcha] = useState(false);
  const [verified, setVerified] = useState(false);
  const [progress, setProgress] = useState(0);
  const [charCount, setCharCount] = useState(0);
  const [audioUrl, setAudioUrl] = useState(null);
  const audioRef = useRef(null);

  const MAX_CHARS = 500;
  const filtered = activeCategory === "all" ? CHARACTERS : CHARACTERS.filter(c => c.category === activeCategory);

  const handleTextChange = (e) => {
    const val = e.target.value;
    if (val.length <= MAX_CHARS) { setText(val); setCharCount(val.length); }
    if (val.length > 0 && step === 1) setStep(2);
    if (val.length === 0) setStep(1);
  };

  const handleGenerate = async () => {
    if (!text.trim()) return;
    setGenerating(true);
    setStep(3);
    setProgress(5);
    setAudioUrl(null);
    setPlaying(false);

    const interval = setInterval(() => {
      setProgress(p => Math.min(p + Math.random() * 8, 90));
    }, 200);

    try {
        let alias = "zundamon";
        if (selectedChar.nameEn.toLowerCase().includes("metan")) alias = "shikoku";
        if (selectedChar.nameEn.toLowerCase().includes("ritsu")) alias = "ritsu";
        if (selectedChar.nameEn.toLowerCase().includes("tsumugi")) alias = "tsumugi";

        const response = await fetch("/api/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            text: text.trim(),
            voice: alias
          })
        });

        clearInterval(interval);
        if (!response.ok) throw new Error("API Error");

        const blob = await response.blob();
        setAudioUrl(URL.createObjectURL(blob));
        setProgress(100);
    } catch (err) {
        clearInterval(interval);
        console.error(err);
        setStep(1);
    } finally {
        setGenerating(false);
    }
  };

  const handleDownload = () => {
    if (!verified) { setShowCaptcha(true); return; }
    setStep(5);
    if (!audioUrl) return;
    const a = document.createElement("a");
    a.href = audioUrl;
    a.download = `voiceflow_${selectedChar.nameEn.replace(/\s+/g,'_').toLowerCase()}.wav`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  };

  const slowModeActive = slowMode || selectedChar.slow;

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@400;500;700;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { background: #030712; }
        @keyframes spin { to { transform: rotate(360deg); } }
        @keyframes wave-0 { from { transform: scaleY(0.3); } to { transform: scaleY(1); } }
        @keyframes wave-1 { from { transform: scaleY(0.5); } to { transform: scaleY(1.2); } }
        @keyframes wave-2 { from { transform: scaleY(0.2); } to { transform: scaleY(0.9); } }
        @keyframes wave-3 { from { transform: scaleY(0.6); } to { transform: scaleY(1.1); } }
        @keyframes pulse-glow { 0%,100% { box-shadow: 0 0 20px rgba(88,61,255,0.4); } 50% { box-shadow: 0 0 40px rgba(88,61,255,0.8); } }
        @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
        @keyframes fadeIn { from { opacity:0; transform:translateY(8px); } to { opacity:1; transform:translateY(0); } }
        @keyframes shimmer { 0% { background-position: -200% 0; } 100% { background-position: 200% 0; } }
        .char-card:hover { transform: translateY(-3px) scale(1.02); }
        .char-card { transition: transform 0.2s ease, box-shadow 0.2s ease; cursor: pointer; }
        .step-dot { transition: all 0.3s ease; }
        ::-webkit-scrollbar { width: 4px; } 
        ::-webkit-scrollbar-track { background: #0f172a; }
        ::-webkit-scrollbar-thumb { background: #334155; border-radius: 2px; }
      `}</style>

      <div style={{
        minHeight: "100vh",
        background: "#030712",
        backgroundImage: "radial-gradient(ellipse at 20% 20%, rgba(88,61,255,0.12) 0%, transparent 50%), radial-gradient(ellipse at 80% 80%, rgba(177,0,114,0.08) 0%, transparent 50%)",
        fontFamily: "'Space Grotesk', sans-serif",
        color: "#f1f5f9",
        padding: "0 0 4rem",
      }}>

        {/* Header */}
        <div style={{
          borderBottom: "1px solid rgba(51,65,85,0.5)",
          padding: "1rem 2rem",
          display: "flex", alignItems: "center", justifyContent: "space-between",
          backdropFilter: "blur(12px)", background: "rgba(3,7,18,0.8)",
          position: "sticky", top: 0, zIndex: 50,
        }}>
          <div style={{ display:"flex", alignItems:"center", gap:12 }}>
            <div style={{ width:36, height:36, borderRadius:10, background:"linear-gradient(135deg,#583DFF,#9c93ff)", display:"flex", alignItems:"center", justifyContent:"center", fontSize:18 }}>🎙️</div>
            <div>
              <div style={{ fontFamily:"'Zen Kaku Gothic New',sans-serif", fontWeight:900, fontSize:18, background:"linear-gradient(90deg,#9c93ff,#f472b6)", WebkitBackgroundClip:"text", WebkitTextFillColor:"transparent" }}>VoiceFlow AI</div>
              <div style={{ fontSize:10, color:"#64748b", letterSpacing:2, textTransform:"uppercase" }}>Japanese TTS · VOICEVOX Powered</div>
            </div>
          </div>
          <div style={{ display:"flex", gap:8, alignItems:"center" }}>
            <div style={{ fontSize:11, color:"#94a3b8", padding:"4px 12px", background:"rgba(88,61,255,0.1)", border:"1px solid rgba(88,61,255,0.3)", borderRadius:20 }}>
              {charCount} / {MAX_CHARS} 文字
            </div>
          </div>
        </div>

        {/* Step indicator */}
        <div style={{ display:"flex", justifyContent:"center", gap:0, padding:"2rem 2rem 0", alignItems:"center" }}>
          {["テキスト入力","キャラ選択","音声生成","プレビュー","ダウンロード"].map((label, i) => (
            <div key={i} style={{ display:"flex", alignItems:"center" }}>
              <div className="step-dot" style={{
                display:"flex", flexDirection:"column", alignItems:"center", gap:6,
              }}>
                <div style={{
                  width: 32, height: 32, borderRadius: "50%",
                  background: step > i + 1 ? "#583DFF" : step === i + 1 ? "linear-gradient(135deg,#583DFF,#9c93ff)" : "#1e293b",
                  border: step === i + 1 ? "2px solid #9c93ff" : step > i+1 ? "2px solid #583DFF" : "2px solid #334155",
                  display:"flex", alignItems:"center", justifyContent:"center",
                  fontSize: step > i+1 ? 14 : 12,
                  fontWeight: 700,
                  color: step >= i+1 ? "#fff" : "#475569",
                  animation: step === i+1 ? "pulse-glow 2s ease infinite" : "none",
                }}>
                  {step > i+1 ? "✓" : i+1}
                </div>
                <div style={{ fontSize:9, color: step >= i+1 ? "#94a3b8" : "#334155", whiteSpace:"nowrap", fontFamily:"'Zen Kaku Gothic New',sans-serif" }}>{label}</div>
              </div>
              {i < 4 && <div style={{ width:40, height:1, background: step > i+1 ? "#583DFF" : "#1e293b", margin:"0 4px", marginBottom:22, transition:"background 0.3s" }}/>}
            </div>
          ))}
        </div>

        <div style={{ maxWidth:960, margin:"0 auto", padding:"2rem" }}>

          {/* STEP 1+2: Text + Slow toggle */}
          <div style={{ animation:"fadeIn 0.4s ease", marginBottom:"1.5rem" }}>
            <div style={{ display:"flex", alignItems:"center", justifyContent:"space-between", marginBottom:10 }}>
              <label style={{ fontSize:13, color:"#94a3b8", fontWeight:600, letterSpacing:1, textTransform:"uppercase" }}>
                📝 テキストを入力
              </label>
              {/* Slow mode toggle */}
              <div style={{ display:"flex", alignItems:"center", gap:10 }}>
                <span style={{ fontSize:12, color: slowModeActive ? "#86efac" : "#64748b" }}>
                  🐢 スロー音声 (ゆっくりモード)
                </span>
                <div
                  onClick={() => setSlowMode(s => !s)}
                  style={{
                    width:44, height:24, borderRadius:12, cursor:"pointer",
                    background: slowMode ? "linear-gradient(90deg,#4ade80,#22c55e)" : "#1e293b",
                    border: "1px solid " + (slowMode ? "#4ade80" : "#334155"),
                    position:"relative", transition:"all 0.3s",
                  }}
                >
                  <div style={{
                    position:"absolute", top:3, left: slowMode ? 22 : 3,
                    width:16, height:16, borderRadius:"50%",
                    background: slowMode ? "#fff" : "#475569",
                    transition:"left 0.3s",
                  }}/>
                </div>
              </div>
            </div>
            <textarea
              value={text}
              onChange={handleTextChange}
              placeholder={"日本語のテキストを入力してください...\n例：ずんだもんなのだ！今日も元気に動画を作るよ！"}
              style={{
                width:"100%", minHeight:140, padding:"1rem 1.2rem",
                background:"#0f172a", border:"1px solid #334155",
                borderRadius:16, color:"#f1f5f9", fontSize:15,
                fontFamily:"'Zen Kaku Gothic New',sans-serif", fontWeight:500,
                resize:"vertical", outline:"none", lineHeight:1.8,
                transition:"border-color 0.2s",
              }}
              onFocus={e => e.target.style.borderColor="#583DFF"}
              onBlur={e => e.target.style.borderColor="#334155"}
            />
            {slowModeActive && (
              <div style={{
                marginTop:8, padding:"8px 14px", borderRadius:10,
                background:"rgba(74,222,128,0.08)", border:"1px solid rgba(74,222,128,0.2)",
                display:"flex", alignItems:"center", gap:8, animation:"fadeIn 0.3s ease",
              }}>
                <span style={{ fontSize:14 }}>🐢</span>
                <span style={{ fontSize:12, color:"#86efac" }}>
                  スロー音声モード有効 — ゆっくり・落ち着いたナレーション (speed: {selectedChar.speed}x)
                </span>
              </div>
            )}
          </div>

          {/* STEP 2: Character Selection */}
          <div style={{ marginBottom:"1.5rem", animation:"fadeIn 0.4s ease 0.1s both" }}>
            <div style={{ display:"flex", alignItems:"center", justifyContent:"space-between", marginBottom:12 }}>
              <label style={{ fontSize:13, color:"#94a3b8", fontWeight:600, letterSpacing:1, textTransform:"uppercase" }}>
                🎌 キャラクターを選択
              </label>
              <div style={{ display:"flex", gap:6 }}>
                {CATEGORIES.map(cat => (
                  <button key={cat.id} onClick={() => setActiveCategory(cat.id)} style={{
                    padding:"4px 12px", borderRadius:20, fontSize:11, fontWeight:700, cursor:"pointer",
                    background: activeCategory === cat.id ? "linear-gradient(90deg,#583DFF,#9c93ff)" : "#1e293b",
                    border: "1px solid " + (activeCategory === cat.id ? "#583DFF" : "#334155"),
                    color: activeCategory === cat.id ? "#fff" : "#64748b",
                    transition:"all 0.2s",
                  }}>{cat.icon} {cat.label}</button>
                ))}
              </div>
            </div>

            <div style={{ display:"grid", gridTemplateColumns:"repeat(3, 1fr)", gap:10 }}>
              {filtered.map(char => (
                <div
                  key={char.id}
                  className="char-card"
                  onClick={() => { setSelectedChar(char); if (step < 2) setStep(2); }}
                  style={{
                    borderRadius:16, padding:"14px 16px",
                    background: selectedChar.id === char.id ? char.bg : "#0f172a",
                    border: `1.5px solid ${selectedChar.id === char.id ? char.color : "#1e293b"}`,
                    boxShadow: selectedChar.id === char.id ? `0 0 20px ${char.color}30` : "none",
                    position:"relative", overflow:"hidden",
                  }}
                >
                  {char.badge && (
                    <div style={{
                      position:"absolute", top:10, right:10,
                      fontSize:9, fontWeight:800, padding:"2px 8px",
                      background: char.category === "popular" ? "rgba(250,175,50,0.15)" : char.category === "narration" ? "rgba(96,165,250,0.15)" : "rgba(167,139,250,0.15)",
                      border: `1px solid ${char.category === "popular" ? "rgba(250,175,50,0.4)" : char.category === "narration" ? "rgba(96,165,250,0.4)" : "rgba(167,139,250,0.4)"}`,
                      color: char.category === "popular" ? "#fbbf24" : char.category === "narration" ? "#60a5fa" : "#a78bfa",
                      borderRadius:20,
                    }}>{char.badge}</div>
                  )}
                  <div style={{ display:"flex", alignItems:"flex-start", gap:10 }}>
                    <div style={{
                      width:40, height:40, borderRadius:12, flexShrink:0,
                      background: `${char.color}20`, border:`1px solid ${char.color}40`,
                      display:"flex", alignItems:"center", justifyContent:"center",
                      fontSize:20,
                      animation: selectedChar.id === char.id ? "float 3s ease infinite" : "none",
                    }}>{char.emoji}</div>
                    <div style={{ flex:1, minWidth:0 }}>
                      <div style={{ fontFamily:"'Zen Kaku Gothic New',sans-serif", fontWeight:900, fontSize:13, color: selectedChar.id === char.id ? char.accent : "#f1f5f9", whiteSpace:"nowrap", overflow:"hidden", textOverflow:"ellipsis" }}>{char.name}</div>
                      <div style={{ fontSize:10, color: selectedChar.id === char.id ? char.color : "#64748b", marginTop:2 }}>{char.style}</div>
                      <div style={{ fontSize:9, color:"#475569", marginTop:3 }}>{char.desc}</div>
                    </div>
                    {selectedChar.id === char.id && (
                      <div style={{ width:20, height:20, borderRadius:"50%", background:`linear-gradient(135deg,${char.color},${char.accent})`, display:"flex", alignItems:"center", justifyContent:"center", flexShrink:0 }}>
                        <svg width="10" height="10" viewBox="0 0 10 10"><path d="M1.5 5l2.5 2.5 4.5-5" stroke="#fff" strokeWidth="1.5" fill="none" strokeLinecap="round"/></svg>
                      </div>
                    )}
                  </div>
                  {char.slow && (
                    <div style={{ marginTop:8, display:"flex", alignItems:"center", gap:4 }}>
                      <span style={{ fontSize:9, color: selectedChar.id === char.id ? "#86efac" : "#4ade8060", letterSpacing:1 }}>🐢 SLOW MODE</span>
                    </div>
                  )}
                  {selectedChar.id === char.id && (
                    <div style={{ marginTop:10 }}>
                      <WaveformBars active={false} color={char.color + "80"} />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Selected char summary + params */}
          <div style={{
            marginBottom:"1.5rem", padding:"16px 20px",
            background:"#0f172a", borderRadius:16, border:`1px solid ${selectedChar.color}30`,
            display:"flex", alignItems:"center", gap:16, animation:"fadeIn 0.4s ease",
          }}>
            <div style={{ fontSize:32, animation:"float 3s ease infinite" }}>{selectedChar.emoji}</div>
            <div style={{ flex:1 }}>
              <div style={{ fontFamily:"'Zen Kaku Gothic New',sans-serif", fontWeight:900, fontSize:16, color: selectedChar.accent }}>
                {selectedChar.name} <span style={{ fontSize:12, color:"#64748b", fontWeight:500 }}>— {selectedChar.style}</span>
              </div>
              <div style={{ display:"flex", gap:16, marginTop:8 }}>
                <div style={{ fontSize:11, color:"#64748b" }}>Speed: <span style={{ color: selectedChar.color, fontWeight:700 }}>{slowModeActive ? selectedChar.speed : "1.0"}x</span></div>
                <div style={{ fontSize:11, color:"#64748b" }}>Pitch: <span style={{ color: selectedChar.color, fontWeight:700 }}>{selectedChar.pitch > 0 ? "+" : ""}{selectedChar.pitch}</span></div>
                <div style={{ fontSize:11, color:"#64748b" }}>Mode: <span style={{ color: slowModeActive ? "#4ade80" : selectedChar.color, fontWeight:700 }}>{slowModeActive ? "🐢 スロー" : "⚡ ノーマル"}</span></div>
              </div>
            </div>
            <button
              onClick={handleGenerate}
              disabled={!text.trim() || generating}
              style={{
                padding:"12px 28px", borderRadius:14, fontWeight:800, fontSize:14, cursor: text.trim() ? "pointer" : "not-allowed",
                background: text.trim() ? `linear-gradient(135deg,#583DFF,#9c93ff)` : "#1e293b",
                border:"none", color: text.trim() ? "#fff" : "#475569",
                display:"flex", alignItems:"center", gap:8,
                opacity: generating ? 0.7 : 1,
                animation: text.trim() && !generating ? "pulse-glow 2s ease infinite" : "none",
                boxShadow: text.trim() ? "0 8px 24px rgba(88,61,255,0.4)" : "none",
                transition:"all 0.2s",
              }}
            >
              {generating ? (
                <><div style={{ width:16,height:16,border:"2px solid rgba(255,255,255,0.3)",borderTopColor:"#fff",borderRadius:"50%",animation:"spin 0.7s linear infinite" }}/> 生成中...</>
              ) : (
                <><span>✦</span> 音声を生成</>
              )}
            </button>
          </div>

          {/* Progress bar */}
          {(generating || step >= 3) && (
            <div style={{ marginBottom:"1.5rem", animation:"fadeIn 0.4s ease" }}>
              <div style={{ display:"flex", justifyContent:"space-between", marginBottom:8 }}>
                <span style={{ fontSize:11, color:"#64748b" }}>AI音声合成中...</span>
                <span style={{ fontSize:11, color: selectedChar.color, fontWeight:700 }}>{Math.min(Math.round(progress),100)}%</span>
              </div>
              <div style={{ height:6, background:"#1e293b", borderRadius:4, overflow:"hidden" }}>
                <div style={{
                  height:"100%", borderRadius:4,
                  background:`linear-gradient(90deg,${selectedChar.color},${selectedChar.accent})`,
                  width:`${Math.min(progress,100)}%`, transition:"width 0.2s ease",
                  backgroundSize:"200% 100%",
                }}/>
              </div>
            </div>
          )}

          {/* STEP 3: Audio Preview */}
          {step >= 3 && progress >= 100 && (
            <div style={{ marginBottom:"1.5rem", animation:"fadeIn 0.5s ease" }}>
              <label style={{ fontSize:13, color:"#94a3b8", fontWeight:600, letterSpacing:1, textTransform:"uppercase", display:"block", marginBottom:12 }}>
                🎧 プレビュー
              </label>
              <audio ref={audioRef} src={audioUrl} onEnded={() => setPlaying(false)} className="hidden" />
              <div style={{
                background:"#0f172a", border:`1px solid ${selectedChar.color}40`,
                borderRadius:20, padding:"20px 24px",
                boxShadow:`0 0 30px ${selectedChar.color}15`,
              }}>
                <div style={{ display:"flex", alignItems:"center", gap:16 }}>
                  <button
                    onClick={() => {
                       const nextState = !playing;
                       setPlaying(nextState);
                       if (audioRef.current) {
                           if (nextState) audioRef.current.play();
                           else audioRef.current.pause();
                       }
                    }}
                    style={{
                      width:52, height:52, borderRadius:"50%", border:"none", cursor:"pointer",
                      background:`linear-gradient(135deg,${selectedChar.color},${selectedChar.accent})`,
                      display:"flex", alignItems:"center", justifyContent:"center",
                      boxShadow:`0 4px 16px ${selectedChar.color}50`,
                      flexShrink:0,
                    }}
                  >
                    {playing
                      ? <div style={{ width:12,height:12,background:"#fff",borderRadius:2 }}/>
                      : <svg width="20" height="20" viewBox="0 0 20 20"><path d="M6 4l12 6-12 6V4z" fill="#fff"/></svg>
                    }
                  </button>
                  <div style={{ flex:1 }}>
                    <div style={{ display:"flex", alignItems:"center", gap:8, marginBottom:10 }}>
                      <span style={{ fontFamily:"'Zen Kaku Gothic New',sans-serif", fontWeight:700, fontSize:14, color: selectedChar.accent }}>{selectedChar.name}</span>
                      <span style={{ fontSize:10, color: selectedChar.color, background:`${selectedChar.color}15`, padding:"2px 8px", borderRadius:20 }}>{selectedChar.style}</span>
                      {slowModeActive && <span style={{ fontSize:10, color:"#4ade80", background:"rgba(74,222,128,0.1)", padding:"2px 8px", borderRadius:20 }}>🐢 スロー</span>}
                    </div>
                    <WaveformBars active={playing} color={selectedChar.color} />
                    <div style={{ display:"flex", justifyContent:"space-between", marginTop:8 }}>
                      <span style={{ fontSize:10, color:"#475569" }}>00:00</span>
                      <div style={{ flex:1, height:2, background:"#1e293b", borderRadius:2, margin:"0 12px", alignSelf:"center", position:"relative" }}>
                        <div style={{ position:"absolute", left:0, top:0, height:"100%", width: playing ? "35%" : "0%", background:`linear-gradient(90deg,${selectedChar.color},${selectedChar.accent})`, borderRadius:2, transition:"width 2s ease" }}/>
                      </div>
                      <span style={{ fontSize:10, color:"#475569" }}>00:0{slowModeActive ? "7" : "5"}</span>
                    </div>
                  </div>
                </div>

                <div style={{ marginTop:16, padding:"12px 16px", background:"#080e1a", borderRadius:12, fontFamily:"'Zen Kaku Gothic New',sans-serif", fontSize:13, color:"#94a3b8", lineHeight:1.8 }}>
                  {text.slice(0,80)}{text.length > 80 ? "..." : ""}
                </div>
              </div>
            </div>
          )}

          {/* STEP 4+5: Captcha + Download */}
          {step >= 3 && progress >= 100 && (
            <div style={{ display:"flex", gap:12, animation:"fadeIn 0.6s ease" }}>
              <button
                onClick={() => setStep(s => Math.max(s-1, 1))}
                style={{
                  padding:"14px 24px", borderRadius:14, fontWeight:700, fontSize:13, cursor:"pointer",
                  background:"#1e293b", border:"1px solid #334155", color:"#94a3b8",
                }}
              >
                ← やり直す
              </button>
              <button
                onClick={handleDownload}
                style={{
                  flex:1, padding:"14px 28px", borderRadius:14, fontWeight:800, fontSize:15, cursor:"pointer",
                  background: verified ? "linear-gradient(135deg,#4ade80,#22c55e)" : "linear-gradient(135deg,#583DFF,#9c93ff)",
                  border:"none", color:"#fff",
                  display:"flex", alignItems:"center", justifyContent:"center", gap:10,
                  boxShadow: verified ? "0 8px 24px rgba(74,222,128,0.4)" : "0 8px 24px rgba(88,61,255,0.4)",
                  animation:"pulse-glow 2s ease infinite",
                  transition:"all 0.3s",
                }}
              >
                {verified
                  ? <><span style={{ fontSize:18 }}>⬇</span> WAVをダウンロード</>
                  : <><span style={{ fontSize:14 }}>🤖</span> 確認してダウンロード</>
                }
              </button>
            </div>
          )}

          {/* Format info */}
          {step >= 3 && progress >= 100 && (
            <div style={{ marginTop:12, display:"flex", gap:8, justifyContent:"center" }}>
              {["WAV 44.1kHz","無料ダウンロード","商用利用可"].map((tag, i) => (
                <div key={i} style={{ fontSize:10, color:"#475569", padding:"4px 12px", background:"#0f172a", border:"1px solid #1e293b", borderRadius:20 }}>{tag}</div>
              ))}
            </div>
          )}

          {/* Landing hint when empty */}
          {!text && (
            <div style={{ textAlign:"center", paddingTop:"1rem", animation:"fadeIn 0.8s ease" }}>
              <div style={{ color:"#334155", fontSize:13, marginBottom:16 }}>人気のキャラクター</div>
              <div style={{ display:"flex", gap:8, justifyContent:"center", flexWrap:"wrap" }}>
                {["🌿 ずんだもん (ゆっくり)", "⚡ 四国めたん (ツンデレ)", "📢 波音リツ (ナレーション)", "😢 春日部つむぎ (泣き)"].map((tag, i) => (
                  <div key={i} style={{ fontSize:11, padding:"6px 14px", background:"#0f172a", border:"1px solid #1e293b", borderRadius:20, color:"#64748b", cursor:"pointer" }}
                    onClick={() => { const chars = [CHARACTERS[1],CHARACTERS[2],CHARACTERS[4],CHARACTERS[6]]; setSelectedChar(chars[i]); }}>
                    {tag}
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      </div>

      {showCaptcha && (
        <CaptchaModal
          onVerify={() => { setShowCaptcha(false); setVerified(true); setStep(5); setTimeout(handleDownload, 300); }}
          onClose={() => setShowCaptcha(false)}
        />
      )}
    </>
  );
}
