# Autonomous Long-Form Explainer Video Pipeline
## Master Blueprint: "Nihar Explains" Style (100% Faceless, Tanglish, Local Voice Cloning)

---

## 1. Project Overview & Specifications

| Dimension | Specification |
| :--- | :--- |
| **Channel Inspiration** | **@NiharExplains** (Unit economics, franchise case studies, financial math, realistic profit verdicts) |
| **Video Format** | **16:9 Widescreen Long-Form YouTube (6 to 10 Minutes, 1080p, 30/60fps)** |
| **Visual Style** | **100% Faceless** (Procedural financial ledgers, animated counter cards, waterfall charts, brand context, B-roll) |
| **Voice Style** | **Human Voice Cloned locally** from `input/audio/same_audio.mp4` |
| **Language & Tone** | **Conversational Telugu + English Mix (Tanglish)** with natural business vocabulary |
| **Data Research** | **Autonomous AI Gathering by default** (with optional human data override) |
| **Audio Engineering** | **-14 LUFS EBU R128 mastering**, vocal presence EQ, **-14dB dynamic music ducking**, tactile procedural SFX |
| **Cost & Autonomy** | **₹0 / $0 Cost**, 100% Local / Free-Tier, **Zero Human Intervention** |

---

## 2. End-to-End System Architecture

```mermaid
flowchart TD
    subgraph S1 ["Phase 1: Autonomous Research & Financial Modeling"]
        A[Topic Trigger: e.g., 'Tea Time Franchise'] --> B[Gemini Flash Free API / Autonomous Agent]
        B --> C[Unit Economics JSON: Capex, Opex, Sales Math, Margins & Risks]
    end

    subgraph S2 ["Phase 2: Tanglish Long-Form Scriptwriting"]
        C --> D[Conversational Tanglish Scriptwriter]
        D --> E[Multi-Chapter Scene Graph: 6-10 Minutes]
    end

    subgraph S3 ["Phase 3: Local Voice Cloning & Timing"]
        F[input/audio/same_audio.mp4] --> G[Voice Profile Extractor]
        E --> H[Local XTTS Voice Synthesizer]
        G --> H
        H --> I[Speech WAV + faster-whisper Word Alignment]
    end

    subgraph S4 ["Phase 4: Dynamic Visual Asset Generation"]
        E --> J[Procedural Financial Ledgers & Waterfalls]
        E --> K[Animated Count-Up Cards & Margin Badges]
        E --> L[Brand Media Fetcher: Logos, Stores, News]
    end

    subgraph S5 ["Phase 5: Audio Mastering & Tactile Sound Design"]
        I --> M[core.audio: -14 LUFS Mastering + Voice EQ]
        M --> N[utils.sfx_generator: Micro-SFX on Numbers]
        N --> O[Dynamic Lo-Fi Music Ducking: -14dB]
    end

    subgraph S6 ["Phase 6: Video Assembly & YouTube Master Package"]
        J & K & L --> P[core.visuals: 16:9 Scene Compositor]
        I --> Q[core.transcriber: Kinetic .ass Subtitles]
        O & P & Q --> R[core.exporter: 1080p H.264 YouTube Master]
        R --> S[output/final/ + Complete Title/Tags/Chapters .txt]
    end
```

---

## 3. Long-Form Chapter Structure (6 to 10 Minutes)

To maintain maximum audience retention in a 100% faceless format, the video is divided into 7 distinct structural chapters:

```
0:00 ─── [Chapter 1: The Hook & Misconception] ──────────────── 0:30
0:30 ─── [Chapter 2: Brand Story & Business Model] ───────────── 1:30
1:30 ─── [Chapter 3: Capex: Setup Cost Ledger] ──────────────── 3:00
3:00 ─── [Chapter 4: Footfall & Daily Order Math] ────────────── 4:45
4:45 ─── [Chapter 5: Monthly P&L & Waterfall Deductions] ─────── 6:15
6:15 ─── [Chapter 6: Hidden Traps, Wastage & Risks] ──────────── 7:15
7:15 ─── [Chapter 7: Final Scorecard, Payback & Verdict] ─────── End
```

### Detailed Scene Breakdown

| Chapter | Time | Visual Elements on Screen | Audio & Sound Design |
| :--- | :--- | :--- | :--- |
| **1. The Hook** | 0:00–0:30 | Shocking revenue claim vs real profit contrast card. | High-tempo hook, sub-bass drop & whoosh SFX. |
| **2. Brand Story** | 0:30–1:30 | Real outlet photos, founder backstory, store formats (Kiosk vs Dine-in). | Conversational Tanglish intro with subtle background beat. |
| **3. Capex Setup** | 1:30–3:00 | **Animated Financial Ledger:** Franchise fee, machinery, interiors, security deposit sliding in line-by-line. | Paper foley & cash register chimes on each expense. |
| **4. Daily Math** | 3:00–4:45 | Counter ticking up cups/day (morning, afternoon, evening rush) × Average Order Value. | Fast UI ticking clicks as numbers count up. |
| **5. Monthly P&L** | 4:45–6:15 | **Waterfall Deduction Chart:** Gross Sales − Raw materials (40%) − Rent − Staff − Electricity. | Tension-building documentary beat. |
| **6. Hidden Traps** | 6:15–7:15 | Spoilage, franchise royalties, competitor density, staff churn. | Warning tone badge with visual callout pop. |
| **7. Final Verdict** | 7:15–End | **Scorecard:** Real Net In-Hand, Payback Period (e.g. 15 months), Final Recommendation. | Resolution chime, channel subscribe bumper. |

---

## 4. Reusing AI-Editor's Existing Codebase

The architecture maximizes code reuse from the existing `AI-Editor` modules:

| Existing Module | Current Functionality | Explainer Pipeline Role |
| :--- | :--- | :--- |
| **`core.audio.AudioPipeline`** | -14 LUFS EBU R128 mastering, vocal EQ, sidechain ducking | Masters cloned voiceover, applies studio EQ, ducks documentary music by -14dB. |
| **`core.transcriber.Transcriber`** | Word-level kinetic `.ass` subtitle generator | Renders high-retention Tanglish kinetic subtitle bars with active-word bounce. |
| **`utils.sfx_generator`** | Procedural synthesis of 12 tactile micro-sounds | Triggers cash registers, paper flips, UI clicks, and whooshes when numbers land. |
| **`utils.graphics_generator`** | Procedural PIL visual metaphor cards | Extended to generate itemized financial ledgers, waterfalls, and metric cards. |
| **`core.visuals.VisualEngine`** | 16:9 and 9:16 compositing, overlays, callouts | Composes the multi-layer visual timeline into a seamless 1080p stream. |
| **`core.exporter.Exporter`** | H.264 High Profile, Closed GOP, QA checks | Produces master MP4, verifies duration/stream integrity, generates metadata `.txt`. |

---

## 5. New Modules to Add (`core/autogen/`)

```
core/autogen/
├── __init__.py
├── voice_clone.py          # Extracts profile from same_audio.mp4 & runs local XTTS synthesis
├── research_agent.py       # Autonomous business researcher & unit economics calculator
├── scriptwriter.py         # Conversational Tanglish script generator (Gemini Flash free API)
├── infographics.py         # Procedural financial ledgers, count-up cards & waterfall charts
├── media_scraper.py        # Automated brand logo & relevant stock B-roll gatherer
└── orchestrator.py         # Master pipeline coordinator (zero-human-intervention runner)
```

### 1. `core/autogen/voice_clone.py` (Local Voice Cloning)
- **Input:** `input/audio/same_audio.mp4`
- **Mechanism:**
  - Extracts clean, high-signal 30–60 second vocal segment.
  - Generates conditioning voice latents using local **XTTS v2**.
  - Synthesizes long-form speech in conversational Tanglish.
  - Aligns speech via `faster-whisper` for word-level timestamps.

### 2. `core/autogen/research_agent.py` (Financial Math Engine)
- Gathers or calculates verified financial data:
  $$\text{Net Profit} = \text{Gross Revenue} - (\text{COGS} + \text{Rent} + \text{Labor} + \text{Utilities} + \text{Royalty})$$
  $$\text{Payback Period (Months)} = \frac{\text{Total Initial Capex}}{\text{Monthly Net Profit}}$$

### 3. `core/autogen/infographics.py` (Visual Directing Engine)
- Renders 1080p motion cards:
  - **Financial Ledger Card:** Expense items slide in sequentially with green/red badges.
  - **Count-Up Metric Badges:** Smooth number transitions from 0 to target values.
  - **Waterfall Deduction:** Bar visual illustrating revenue decreasing as expenses are deducted.
  - **Verdict Summary:** High-contrast verdict box with ROI rating.

---

## 6. Execution Roadmap & Phases

```
┌────────────────────────────────────────────────────────┐
│ Phase 1: Voice Clone Pipeline & Profile Extraction     │
│ - Extract clean vocal sample from same_audio.mp4       │
│ - Configure local XTTS v2 Tanglish synthesis           │
│ - Verify word-level timestamp alignment with whisper   │
└────────────────────────────────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Phase 2: Autonomous Research & Tanglish Scriptwriter   │
│ - Prompt engine for Capex/Opex unit economics          │
│ - 7-chapter long-form Tanglish script generator        │
│ - Structured Director JSON output                      │
└────────────────────────────────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Phase 3: Procedural Infographics & Visual Cards        │
│ - Build animated financial ledger generator            │
│ - Build count-up currency badges & waterfall charts    │
│ - Brand logo & B-roll fetcher                          │
└────────────────────────────────────────────────────────┘
                           │
                           ▼
┌────────────────────────────────────────────────────────┐
│ Phase 4: Full Pipeline Assembly & Master Testing       │
│ - Integrate with core.audio (-14 LUFS + ducking + SFX) │
│ - Burn kinetic subtitles via core.transcriber          │
│ - End-to-end test on sample topic (Tea Time Franchise) │
│ - Validate YouTube master export & metadata package    │
└────────────────────────────────────────────────────────┘
```

---

## 7. Zero-Intervention Execution Command

Once built, running a full long-form video creation job requires just a single command:

```bash
python main.py autogen --topic "Tea Time Franchise Profit Breakdown" --lang tanglish
```

The system will:
1. Research the business model and compute unit economics.
2. Write the 7-chapter Tanglish script.
3. Synthesize narration using the cloned voice from `same_audio.mp4`.
4. Generate all itemized ledgers, charts, and animations.
5. Master audio to -14 LUFS with ducked lo-fi music and tactile SFX.
6. Export the final 1080p YouTube master video to `output/final/`.
7. Output the complete YouTube package (`title`, `description`, `chapters`, `tags`).
