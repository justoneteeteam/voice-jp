# 🎨 UI — VoiceFlow AI

> Design system, component structure, and interface decisions for the web frontend (beta).

---

## Design Philosophy

- **CLI-first, UI-second** — The web interface is a convenience layer, not the primary product
- **Accessible to non-developers** — Japanese creators with no coding background must be able to use it within 3 minutes
- **Minimal friction** — One screen, one action: paste text → pick voice → generate

---

## Color System

Defined in `tailwind.config` using Material Design 3 color tokens:

| Token | Hex | Usage |
|-------|-----|-------|
| `primary` | `#583DFF` | CTAs, active states, icons |
| `primary-container` | `#9c93ff` | Hover fills, selection backgrounds |
| `surface` | `#fbf4ff` | Page background |
| `surface-container` | `#eee4ff` | Card backgrounds |
| `on-background` | `#33284f` | Body text |
| `on-surface-variant` | `#61557f` | Secondary/muted text |
| `tertiary` | `#b10072` | Premium badge, accent highlights |
| `outline-variant` | `#b4a6d5` | Borders, dividers |

**Gradient (hero / CTA):**
```css
background: linear-gradient(135deg, #583DFF 0%, #9c93ff 100%);
```

---

## Typography

| Role | Font | Weight | Usage |
|------|------|--------|-------|
| `headline` | Plus Jakarta Sans + Noto Sans JP | 700–900 | H1, H2, card titles |
| `body` | Be Vietnam Pro + Noto Sans JP | 400–500 | Paragraphs, descriptions |
| `label` | Plus Jakarta Sans + Noto Sans JP | 500–700 | Nav links, button text, tags |

Font loading: Google Fonts CDN via `<link>` in `<head>`.

---

## Layout

```
┌─────────────────────────────────────────────┐
│  TopNavBar (fixed, glass blur)               │
│  Logo | Links | CTA Button                  │
├─────────────────────────────────────────────┤
│  Hero Section                               │
│  ┌─────────────────┐  ┌───────────────────┐ │
│  │ Headline + CTA  │  │  Editor Mockup UI │ │
│  │ (flex-[0.5])    │  │  (dark card)      │ │
│  └─────────────────┘  └───────────────────┘ │
├─────────────────────────────────────────────┤
│  Voice Selection Grid (2–5 cols responsive) │
├─────────────────────────────────────────────┤
│  3-Step Workflow                            │
├─────────────────────────────────────────────┤
│  Problem/Solution Cards (3-col grid)        │
├─────────────────────────────────────────────┤
│  Comparison Table                           │
├─────────────────────────────────────────────┤
│  Final CTA Banner (gradient full-width)     │
├─────────────────────────────────────────────┤
│  Footer                                     │
└─────────────────────────────────────────────┘
```

---

## Key Components

### `TopNavBar`
- Fixed, `z-50`, glassmorphism background (`backdrop-filter: blur(20px)`)
- Height: `h-16`
- CTA: rounded-full gradient button with hover scale

### `VoiceCard`
- Aspect ratio: `4/5`
- Layered: image → gradient overlay → character info + play button
- Border highlight on hover: `border-primary`
- Bottom bar: engine badge + radio selector
- Image technique: `object-cover` with `object-position` + `scale()` to crop to face

### `EditorMockup` (Hero)
- Dark card (`bg-[#12062c]`), rounded-3xl
- Waveform: repeated `div` bars with varying heights and `bg-primary` colors
- Play button overlay: semi-opaque backdrop with centered icon
- Progress bar: gradient fill over grey track

### `WorkflowStep`
- Numbered circle badge (primary color, shadow)
- White card, hover shadow transition
- Dashed connector line between steps (CSS `border-dashed`, `absolute` positioned)

### `ComparisonTable`
- Full-width, rounded-3xl overflow container
- `divide-y` row separators
- Primary column: bold + check_circle icon
- Competitor column: muted text

### `CTABanner`
- `hero-gradient` background, `rounded-[2.5rem]`
- Decorative oversized mic icon (absolute, low opacity)
- White button with `text-primary` for contrast inversion

---

## Responsive Breakpoints

| Breakpoint | Columns | Notes |
|------------|---------|-------|
| Mobile (default) | 2 cols (voice grid), 1 col (workflow) | Stacked layout |
| `md` (768px+) | 5 cols (voice grid), 3 cols (workflow) | Full layout |
| `lg` (1024px+) | Max-width containers kick in | No additional changes |

---

## Interaction States

| Element | Default | Hover | Active |
|---------|---------|-------|--------|
| Primary button | `shadow-xl` | `scale(1.02)` | `scale(0.95)` |
| Voice card | `border-transparent` | `border-primary` | — |
| Nav link | `text-on-surface-variant` | `text-primary` | — |
| Final CTA button | — | `scale(1.05)` | `scale(0.95)` |

---

## Web Editor UI (Planned — `/app` route)

```
┌─────────────────────────────────────────────────┐
│  Script Editor                                  │
│  ┌───────────────────────────────────────────┐  │
│  │  textarea: paste or type Japanese text    │  │
│  └───────────────────────────────────────────┘  │
│                                                 │
│  Voice Selector  [ずんだもん ▼]                  │
│  Speed           [──●────────] 0.80x            │
│  Pitch           [────●───────] +0              │
│  Mode            [● スロー  ○ ノーマル]           │
│                                                 │
│  [ ▶ 音声を生成する ]                            │
│                                                 │
│  ─ Output ──────────────────────────────────── │
│  ┌───────────────────────────────────────────┐  │
│  │  ▶  ██████████░░░░  00:04 / 00:07        │  │
│  │  [ ⬇ WAV ]  [ ⬇ MP3 ]                   │  │
│  └───────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

**Stack:** Astro (SSR) + React islands for interactive controls + Tailwind CSS  
**State:** React `useState` for voice params; `fetch` to `/api/generate` endpoint
