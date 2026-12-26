# Support Assistant — Chat UI Design (Phase 6)

> **Status:** Implemented in `frontend/` (Phase 6).  
> **Approved:** 2026-12-23  
> **Scope:** Test Phase 2 chat API (`POST /api/v1/assistant/chat/`) from the browser. MCP confirmations (Phase 5) reserved as UI placeholders.

## Goals

1. Chat with the assistant using the same JWT auth as the ticket app.
2. **Messaging-style** UI — light canvas, soft bubbles, **bright** action buttons (distinct from the ticket dashboard).
3. Show **sources** when `grounded_in_knowledge_base` is true (transparency for KB-backed answers).
4. Support **conversation_id** continuity (multi-turn in one thread).
5. Run as **React + Vite** on `:5173`; ticket pages stay Django + Alpine.

## Non-goals (this slice)

- Ticket CRUD inside React (stay on `/dashboard/`).
- Full LangGraph / MCP confirm flows (banner designed, wired later).
- Mobile native app.

---

## Information architecture

```mermaid
flowchart LR
  subgraph django [Django_8002]
    LoginPage["/login/"]
    Dashboard["/dashboard/"]
    NavLink["Nav: Support Assistant"]
  end
  subgraph vite [React_5173]
    ReactLogin["/login"]
    ChatApp["/chat"]
  end
  subgraph api [DRF_API]
    Token["POST /auth/token/"]
    Chat["POST /assistant/chat/"]
    Convs["GET /assistant/conversations/"]
  end
  LoginPage --> Token
  NavLink -->|same tab| ChatApp
  ReactLogin --> Token
  ChatApp --> Chat
  ChatApp --> Convs
```

**Entry (approved):** Django navbar **“Support Assistant”** → **same-tab** navigation to the React app (`http://localhost:5173` in dev). React **login** when JWT is missing (same seeded users). Optional later: shared token handoff — not in v1 (cross-origin).

---

## Layout (desktop)

Two-column **chat workspace**: white conversation sidebar + warm **chat canvas**.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ SIDEBAR (white)      │ CHAT PANEL (light beige canvas #efeae2, soft texture) │
│ ─────────────────    │ ───────────────────────────────────────────────────── │
│ Chats    [✎ new]     │ ← Tickets   Support Assistant        EC ▾             │
│ [🔍 Search chats]    │ (thin white header bar, subtle shadow)                │
│                      │                                                       │
│ ● SLA policy    5:30 │    ┌─ white bubble ─────────────┐                      │
│   Last msg preview…  │    │ 🤖 Assistant               │                      │
│                      │    │ P1 Critical: 30 min…       │                      │
│   Login issue  Yday  │    │ sources · KB badge         │                      │
│                      │    └────────────────────────────┘  5:30 PM              │
│                      │              ┌─ mint bubble ───────────┐                │
│                      │              │ What is our SLA policy? │  5:29 ✓✓     │
│                      │              └─────────────────────────┘                │
│                      │                                                       │
│                      │  ╭──────────────────────────────────────╮ (●) Send   │
│                      │  │ Type a message                       ╰─ bright green│
│                      │  ╰──────────────────────────────────────╯   circular  │
└──────────────────────┴───────────────────────────────────────────────────────┘
```

### Mobile (&lt; md)

- Sidebar becomes **drawer** (hamburger) or **single column** with “Chats” sheet.
- Message thread and composer stay full width.

---

## Visual system — chat UI

**Feel:** airy, friendly, messaging-first — aligned with the ticket app **primary blue** palette (`primary-600` / `#2563eb`).

### Palette (Tailwind `theme.extend.colors.chat`)

| Token | Hex / class | Usage |
|--------|-------------|--------|
| `chat-canvas` | `#efeae2` | Main thread background (warm light beige) |
| `chat-canvas-pattern` | optional 3% opacity SVG doodles | Subtle textured wallpaper (CSS only) |
| `chat-sidebar` | `#ffffff` | Left column + composer shell |
| `chat-sidebar-hover` | `#f5f6f6` | List row hover / selected chat |
| `chat-outgoing` | `#dbeafe` | **Your** message bubble (`primary-100`) |
| `chat-outgoing-text` | `#111b21` | Body text on outgoing |
| `chat-incoming` | `#ffffff` | **Assistant** bubble |
| `chat-incoming-shadow` | `shadow-sm` | Lift incoming bubbles off canvas |
| `chat-accent` | `#2563eb` | Send button, primary CTAs (`primary-600`) |
| `chat-accent-hover` | `#1d4ed8` | Hover / pressed (`primary-700`) |
| `chat-accent-muted` | `#dbeafe` | “From knowledge base” badge background |
| `chat-header` | `#f0f2f5` | Top bars (sidebar + chat) |
| `chat-meta` | `#667781` | Timestamps, previews |
| `chat-danger` | `#ef5350` | Errors / failed send |
| `chat-warn` | `#fff8e1` + amber border | Not in KB (abstention) |

### Message bubbles

| Element | Spec |
|---------|------|
| Corner radius | `rounded-2xl` (~16px); **tail corner** smaller (`rounded-br-sm` outgoing / `rounded-bl-sm` incoming) |
| Max width | `max-w-[85%]` md `max-w-[65%]` |
| Padding | `px-3 py-2` |
| User alignment | **Right**, outgoing mint |
| Assistant alignment | **Left**, white + avatar chip (🤖 or “AI” circle in `chat-accent`) |
| Timestamp | `text-[11px] text-chat-meta` bottom-right inside bubble |
| Typing / loading | Three animated dots in incoming-style bubble |

### Buttons (bright, tactile)

| Control | Style |
|---------|--------|
| **Send** | Circle `h-12 w-12`, `bg-chat-accent`, white arrow icon, shadow-md, scale on press |
| **New chat** | Pill `bg-chat-accent` + white text, or floating `+` on mobile |
| **Login** | Full-width `bg-chat-accent` rounded-xl, white text, soft shadow |
| **Secondary** (“Back to tickets”) | White/outline, gray text — does not compete with send |
| **Suggestion chips** | White pills on canvas, green border on hover |

### Login screen

- Full viewport `chat-canvas` (light) with centered **white card** (rounded-2xl, shadow-lg).
- Small TM + “Support Assistant” wordmark at top of card.
- Inputs: white, rounded-xl, light gray border, focus ring `chat-accent`.
- No dark mode in v1 (keeps the demo simple).

### Typography

- **Font:** `Inter` or system-ui stack.
- Body `text-[15px]` leading relaxed; meta `text-xs`.

### Motion (subtle polish)

- New message: `animate-in fade-in slide-in-from-bottom-1` (~200ms).
- Send button: `active:scale-95`.
- Sidebar row: background transition 150ms.

---

## Screens

### 1. Login (`/login`)

**Light** login card on beige canvas (see palette above):

- Email + password — rounded-xl inputs, bright green **Sign in** button.
- `POST VITE_API_URL/auth/token/` → store `access` + `refresh` in `sessionStorage` (keys aligned with `auth.js`: document in README).
- On success → navigate to `/chat`.
- Demo hint: `requestor@example.com` / `changeme123` (dev only, subtle footnote).

### 2. Chat (`/chat`) — protected route

| Zone | Behaviour |
|------|-----------|
| **Header** | `chat-header` bar: back to tickets, title, avatar menu (logout) |
| **Sidebar** | White conversation list — title, preview line, time; selected row `chat-sidebar-hover` + green left border |
| **Thread** | Messages on `chat-canvas`; auto-scroll; date separators (“Today”) in small gray pills |
| **Assistant message** | White incoming bubble + **Light Markdown** (`react-markdown`, no raw HTML) |
| **Sources row** | Small muted chips under bubble (file names) |
| **Grounding badge** | “From knowledge base” (`chat-accent-muted`) vs amber abstention strip |
| **Composer** | White rounded-2xl bar on canvas; **circular bright green Send**; Enter to send |
| **Empty state** | Centered icon + floating **suggestion pills** on canvas (prefill composer) |

### 3. Future: confirmation strip (Phase 5)

Reserved **sticky bar** above composer when API returns `requires_confirmation: true`:

```
┌─────────────────────────────────────────────────────────────┐
│ Create ticket "Login issue" (high priority)?  [Confirm] [Cancel] │
└─────────────────────────────────────────────────────────────┘
```

Not functional until backend adds the field — styles documented now.

---

## API mapping (Phase 2 today)

| UI action | API |
|-----------|-----|
| Login | `POST /api/v1/auth/token/` |
| Send message | `POST /api/v1/assistant/chat/` body: `{ message, conversation_id? }` |
| New chat | Omit `conversation_id` on first send; store returned `conversation_id` |
| Sidebar refresh | `GET /api/v1/assistant/conversations/` |
| Open past chat | `GET /api/v1/assistant/conversations/:id/` (read-only history; send continues thread) |

**401:** redirect to `/login`.  
**503:** toast — KB not indexed / missing API key.  
**502:** toast — Gemini error (show `errors.detail`).

---

## Technical shape (after approval)

```
frontend/
  package.json          # Vite, React 19, TypeScript, Tailwind v4 or v3
  vite.config.ts        # proxy /api → localhost:8002 optional
  .env.example          # VITE_API_URL=http://localhost:8002/api/v1
  src/
    main.tsx
  App.tsx               # Router
    api/client.ts       # fetch + Bearer
    auth/token.ts       # sessionStorage
    pages/LoginPage.tsx
    pages/ChatPage.tsx
    components/
      AppHeader.tsx
      ConversationSidebar.tsx
      MessageList.tsx
      MessageBubble.tsx
      SourceChips.tsx
      ChatComposer.tsx
      ConfirmBar.tsx    # placeholder
```

**Backend (small):** `django-cors-headers` in dev — allow `http://localhost:5173`.

**Django navbar:** one link “Support Assistant” → `VITE_PUBLIC_ASSISTANT_URL` or hardcoded dev URL.

---

## Docker dev

| Service | URL |
|---------|-----|
| Django / API | `http://localhost:8002` |
| Vite (host) | `http://localhost:5173` |
| Vite env | `VITE_API_URL=http://localhost:8002/api/v1` |

User runs `npm run dev` in `frontend/` alongside `docker compose up` (no Vite in Docker required for v1).

---

## Accessibility (WCAG-minded)

- Focus ring on inputs/buttons (`focus:ring-chat-accent`).
- `aria-live="polite"` on thread for new assistant messages.
- Composer `aria-label="Message"`.
- Sufficient contrast on primary buttons (existing palette).

---

## Approved decisions

| Topic | Choice |
|--------|--------|
| Layout | **Two-column** — sidebar + main thread |
| Entry from Django | **Same tab** link to Vite dev URL |
| Message rendering | **Light Markdown** for assistant replies |
| Auth | React login page → JWT in `sessionStorage` |
| Visual style | Light gray canvas, blue-tint outgoing bubbles, `primary-600` actions |
| Branding | Shared **primary blue** with Django ticket UI |

## Review checklist

- [x] Two-column layout (sidebar + thread)
- [x] Login inside React
- [x] Navbar link — same tab
- [x] Markdown assistant messages
- [x] Light canvas + bright action buttons
- [x] Suggestion chips on empty state

---

## Implementation (next step)

1. Scaffold `frontend/` + CORS.
2. Implement Login + Chat pages.
3. Add navbar link in Django.
4. Document `make assistant-dev` or README section.