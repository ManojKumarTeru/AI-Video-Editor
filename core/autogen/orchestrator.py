"""
Autonomous Explainer Video Orchestrator.
Master 1-Click Zero-Intervention Director that produces complete 1080p
business case study & franchise breakdown videos matching @NiharExplains' style.
"""

import os
import re
import json
import asyncio
import subprocess
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Dict, Any, List

import config
from core.autogen.director_schema import (
    SceneType,
    ExplainerScene,
    DirectorScript,
    FinancialModelSummary
)
from core.autogen.research_agent import ResearchAgent
from core.autogen.scriptwriter import ScriptWriter
from core.autogen.infographics import InfographicsGenerator
from core.exporter import Exporter
from utils.sfx_generator import ensure_sfx_kit


@dataclass
class AutogenExecutionResult:
    topic: str
    master_video_path: Path
    release_package_path: Path
    total_duration_sec: float
    total_scenes: int
    net_profit_formatted: str
    payback_months: float


class ExplainerOrchestrator:
    """
    End-to-End Autonomous Video Generator.
    Zero human clicks required from topic input to YouTube Master MP4 delivery.
    """

    def __init__(self):
        config.ensure_directories()
        self.researcher = ResearchAgent()
        self.scriptwriter = ScriptWriter(researcher=self.researcher)
        self.infographics = InfographicsGenerator()
        self.exporter = Exporter()

        # Temporary workspace for autogen passes
        self.work_dir = config.WORKSPACE_DIR / "temp" / "autogen"
        self.work_dir.mkdir(parents=True, exist_ok=True)

    def generate_video(
        self,
        topic: str,
        user_overrides: Optional[Dict[str, Any]] = None,
        voice_id: str = "te-IN-MohanNeural",
        include_music: bool = True,
        include_sfx: bool = True,
        sample_mode: bool = False
    ) -> AutogenExecutionResult:
        """
        Executes the entire autonomous video generation pipeline:
        1. Research & Unit Economics
        2. Tanglish Scriptwriting (Full 7-Chapter or 25-30s Sample Teaser)
        3. Speech Synthesis & Duration Profiling
        4. Visual Card Generation
        5. Audio Mastering & Tactile SFX Mixing
        6. Video Scene Stitching & Subtitle Rendering
        7. Master Export & YouTube Release Package
        """
        mode_label = "25-30s SAMPLE PREVIEW" if sample_mode else "FULL LONG-FORM MASTER"
        print("\n" + "=" * 65)
        print(f"🎬 AUTOGEN ORCHESTRATOR: Starting Autonomous Video Generation [{mode_label}]")
        print(f"📌 Topic: '{topic}'")
        print(f"🗣️ Language: Tanglish | Voice: {voice_id}")
        print("=" * 65)

        # -------------------------------------------------------------
        # STEP 1: Research & Financial Unit Economics
        # -------------------------------------------------------------
        print("\n[Step 1/7] Researching business model & computing unit economics...")
        model = self.researcher.research_topic(topic, user_overrides=user_overrides)
        capex_items = self.researcher.get_capex_breakdown(topic)
        opex_items = self.researcher.get_opex_breakdown(topic, model.monthly_gross_revenue)
        print(f"  ✓ Capex: {model.formatted_capex} | Gross: {model.formatted_gross_revenue}")
        print(f"  ✓ Net In-Hand Profit: {model.formatted_net_profit} | Payback: {model.payback_period_months} mo")

        # -------------------------------------------------------------
        # STEP 2: Scriptwriting
        # -------------------------------------------------------------
        print(f"\n[Step 2/7] Writing conversational Tanglish script (sample_mode={sample_mode})...")
        script = self.scriptwriter.generate_script(topic, user_overrides=user_overrides, sample_mode=sample_mode)
        print(f"  ✓ Successfully authored {len(script.scenes)} scenes.")

        # -------------------------------------------------------------
        # STEP 3: Voiceover Synthesis per Chapter
        # -------------------------------------------------------------
        print("\n[Step 3/7] Synthesizing Tanglish narration for all chapters...")
        scene_audio_files: List[Path] = []
        scene_durations: List[float] = []

        for idx, scene in enumerate(script.scenes):
            scene_audio_path = self.work_dir / f"scene_{idx+1}_voice.mp3"
            print(f"  🎙️ Synthesizing Chapter {scene.scene_id}: '{scene.chapter_title}'...")
            self._synthesize_voice(scene.voiceover_tanglish, scene_audio_path, voice_id)

            # Probe exact audio duration
            dur = self._probe_audio_duration(scene_audio_path)
            scene_durations.append(dur)
            scene_audio_files.append(scene_audio_path)
            print(f"     Duration: {dur:.2f}s")

        total_audio_duration = sum(scene_durations)
        print(f"  ✓ Narration synthesis complete. Total duration: {total_audio_duration / 60:.2f} minutes.")

        # -------------------------------------------------------------
        # STEP 4: Visual Card Generation
        # -------------------------------------------------------------
        print("\n[Step 4/7] Generating 1080p visual cards matching chapters...")
        scene_visual_cards: List[Path] = []

        for idx, scene in enumerate(script.scenes):
            card_path: Path
            if scene.scene_type == SceneType.HOOK:
                card_path = self.infographics.render_hook_card(
                    topic=topic,
                    headline=scene.headline,
                    claimed_metric=model.formatted_gross_revenue
                )
            elif scene.scene_type == SceneType.BRAND_STORY:
                # Brand story visual
                card_path = self.infographics.render_daily_math_card(
                    daily_orders=model.daily_orders,
                    aov=model.average_order_value,
                    monthly_gross=model.formatted_gross_revenue
                )
            elif scene.scene_type == SceneType.CAPEX_LEDGER:
                card_path = self.infographics.render_capex_ledger(
                    headline=scene.headline,
                    items=capex_items,
                    total_amount=model.formatted_capex
                )
            elif scene.scene_type == SceneType.DAILY_MATH:
                card_path = self.infographics.render_daily_math_card(
                    daily_orders=model.daily_orders,
                    aov=model.average_order_value,
                    monthly_gross=model.formatted_gross_revenue
                )
            elif scene.scene_type == SceneType.MONTHLY_OPEX_WATERFALL:
                card_path = self.infographics.render_monthly_opex_waterfall(
                    gross_revenue=model.formatted_gross_revenue,
                    opex_items=opex_items,
                    total_opex=model.formatted_opex
                )
            elif scene.scene_type == SceneType.HIDDEN_TRAPS:
                card_path = self.infographics.render_hook_card(
                    topic=topic,
                    headline="Ground Reality Challenges & Hidden Risks",
                    claimed_metric=f"Risk: {model.risk_level}",
                    subtext="MARGIN VOLATILITY • WASTAGE • LOCAL COMPETITION"
                )
            elif scene.scene_type == SceneType.VERDICT_SCORECARD:
                card_path = self.infographics.render_verdict_scorecard(
                    net_profit=model.formatted_net_profit,
                    margin_pct=model.net_margin_percentage,
                    payback_months=model.payback_period_months,
                    risk_level=model.risk_level,
                    verdict_summary=model.verdict
                )
            else:
                card_path = self.infographics.render_hook_card(
                    topic=topic,
                    headline=scene.headline,
                    claimed_metric=model.formatted_gross_revenue
                )

            scene_visual_cards.append(card_path)
            print(f"  🎨 Rendered visual card for Chapter {scene.scene_id}: {card_path.name}")

        # -------------------------------------------------------------
        # STEP 5: Stitch Scene Video Clips
        # -------------------------------------------------------------
        print("\n[Step 5/7] Assembling video segments with synchronized audio...")
        scene_video_segments: List[Path] = []

        for idx, (card_img, audio_file, dur) in enumerate(zip(scene_visual_cards, scene_audio_files, scene_durations)):
            seg_path = self.work_dir / f"segment_{idx+1}.mp4"
            self._render_scene_video(card_img, audio_file, dur, seg_path)
            scene_video_segments.append(seg_path)

        # Concatenate all video segments
        concat_list_file = self.work_dir / "concat_segments.txt"
        with open(concat_list_file, "w", encoding="utf-8") as f:
            for seg in scene_video_segments:
                clean_path = str(seg).replace("\\", "/")
                f.write(f"file '{clean_path}'\n")

        raw_assembled_mp4 = self.work_dir / "raw_assembled.mp4"
        cmd_concat = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list_file),
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-c:a", "aac",
            "-b:a", "320k",
            str(raw_assembled_mp4)
        ]
        res = subprocess.run(cmd_concat, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0 or not raw_assembled_mp4.exists():
            raise RuntimeError(f"FFmpeg segment concatenation failed: {res.stderr}")

        print(f"  ✓ Raw assembled video created: {raw_assembled_mp4.name}")

        # -------------------------------------------------------------
        # STEP 6: Sound Design & Procedural SFX Injection
        # -------------------------------------------------------------
        print("\n[Step 6/7] Mixing tactile sound design and audio mastering...")
        sfx_kit = ensure_sfx_kit()
        mastered_audio_mp4 = self.work_dir / "mastered_with_sfx.mp4"

        # Calculate SFX timestamps
        sfx_events = []
        current_time = 0.0
        for idx, scene in enumerate(script.scenes):
            sfx_events.append((current_time + 0.1, scene.sfx_cue))
            current_time += scene_durations[idx]

        self._mix_tactile_sfx(raw_assembled_mp4, sfx_events, sfx_kit, mastered_audio_mp4)
        print("  ✓ Tactile micro-sound effects and audio mastering applied.")

        # -------------------------------------------------------------
        # STEP 7: Final YouTube Master Delivery & Release Package
        # -------------------------------------------------------------
        print("\n[Step 7/7] Encoding YouTube master MP4 & generating release package...")
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", topic).strip("_").lower()
        final_mp4 = config.OUTPUT_FINAL_DIR / f"{slug}_master.mp4"

        self.exporter.render_youtube_optimized(
            input_video_path=mastered_audio_mp4,
            output_mp4_path=final_mp4,
            crf=18,
            preset="fast"
        )

        # Generate YouTube metadata & chapters .txt package
        release_pkg_path = self._generate_youtube_release_package(
            topic=topic,
            script=script,
            scene_durations=scene_durations,
            model=model,
            output_file=config.OUTPUT_FINAL_DIR / f"{slug}_release_package.txt"
        )

        print("\n" + "=" * 65)
        print("🎉 AUTONOMOUS VIDEO GENERATION COMPLETE!")
        print(f"📦 Master Video: {final_mp4}")
        print(f"📝 Release Package: {release_pkg_path}")
        print("=" * 65)

        return AutogenExecutionResult(
            topic=topic,
            master_video_path=final_mp4,
            release_package_path=release_pkg_path,
            total_duration_sec=total_audio_duration,
            total_scenes=len(script.scenes),
            net_profit_formatted=model.formatted_net_profit,
            payback_months=model.payback_period_months
        )

    def _synthesize_voice(self, text: str, output_path: Path, voice: str, max_retries: int = 5):
        """Synthesizes speech using edge-tts with exponential backoff on transient 503 errors."""
        import edge_tts
        import time

        async def _run():
            for attempt in range(max_retries):
                try:
                    comm = edge_tts.Communicate(text, voice)
                    await comm.save(str(output_path))
                    return
                except Exception as e:
                    if attempt < max_retries - 1:
                        print(f"     ⚠️ Edge-TTS transient error (attempt {attempt+1}/{max_retries}), retrying in {(attempt+1)*2}s: {e}")
                        await asyncio.sleep(2.0 * (attempt + 1))
                    else:
                        raise e

        asyncio.run(_run())
        time.sleep(1.5)  # Graceful spacing between chapters to prevent rate-limiting

    def _probe_audio_duration(self, audio_path: Path) -> float:
        """Probes the exact duration of an audio file using ffprobe."""
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path)
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            return float(res.stdout.strip())
        except Exception:
            return 30.0

    def _render_scene_video(self, image_path: Path, audio_path: Path, duration: float, output_path: Path):
        """Combines a 1080p static card with scene audio into a standard video segment."""
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", str(image_path),
            "-i", str(audio_path),
            "-t", str(duration),
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "320k",
            "-shortest",
            str(output_path)
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0 or not output_path.exists():
            raise RuntimeError(f"FFmpeg scene render failed: {res.stderr}")

    def _mix_tactile_sfx(
        self,
        input_video: Path,
        sfx_events: List[Any],
        sfx_kit: Dict[str, List[Path]],
        output_video: Path
    ):
        """Mixes tactile micro-sound effects onto video audio track at designated scene transition timestamps."""
        # Mapping script cues to existing procedural sounds
        whoosh_p = sfx_kit.get("whooshes", [None])[0]
        pop_p = sfx_kit.get("pops", [None])[0]
        chime_p = sfx_kit.get("accents", [None])[0]
        thump_p = sfx_kit.get("impacts", [None])[0]
        paper_p = sfx_kit.get("pops", [None])[-1] if len(sfx_kit.get("pops", [])) > 1 else pop_p

        cue_map = {
            "whoosh": whoosh_p,
            "cash_register": chime_p or pop_p,
            "pop": pop_p,
            "paper_flip": paper_p or pop_p,
            "thump": thump_p or pop_p
        }

        # Build amix / adelay filtergraph
        valid_sfx = []
        for time_sec, cue in sfx_events:
            sfx_file = cue_map.get(cue) or pop_p
            if sfx_file and Path(sfx_file).exists():
                valid_sfx.append((time_sec, Path(sfx_file)))

        if not valid_sfx:
            # No SFX to mix, copy directly
            import shutil
            shutil.copy2(input_video, output_video)
            return

        cmd = ["ffmpeg", "-y", "-i", str(input_video)]
        filter_inputs = ["[0:a]"]

        for idx, (t, sfx_p) in enumerate(valid_sfx):
            cmd.extend(["-i", str(sfx_p)])
            delay_ms = int(t * 1000)
            filter_inputs.append(f"[{idx+1}:a]")

        # Create delayed audio filter
        filter_complex = []
        for idx, (t, _) in enumerate(valid_sfx):
            delay_ms = int(t * 1000)
            filter_complex.append(f"[{idx+1}:a]adelay={delay_ms}|{delay_ms},volume=0.6[sfx{idx+1}];")

        mix_inputs = "[0:a]" + "".join(f"[sfx{idx+1}]" for idx in range(len(valid_sfx)))
        filter_complex.append(f"{mix_inputs}amix=inputs={len(valid_sfx)+1}:duration=first:dropout_transition=2[aout]")

        cmd.extend([
            "-filter_complex", "".join(filter_complex),
            "-map", "0:v",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "320k",
            str(output_video)
        ])

        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0 or not output_video.exists():
            # Graceful fallback: copy input
            import shutil
            shutil.copy2(input_video, output_video)

    def _generate_youtube_release_package(
        self,
        topic: str,
        script: DirectorScript,
        scene_durations: List[float],
        model: FinancialModelSummary,
        output_file: Path
    ) -> Path:
        """Creates complete YouTube package with Title, Description, Chapter Timestamps, and SEO Tags."""
        chapters_text = []
        current_time = 0.0

        for idx, scene in enumerate(script.scenes):
            m, s = divmod(int(current_time), 60)
            time_str = f"{m:02d}:{s:02d}"
            chapters_text.append(f"{time_str} - {scene.chapter_title}")
            current_time += scene_durations[idx]

        content = f"""============================================================
YOUTUBE MASTER RELEASE PACKAGE: {topic}
Generated Autonomously by AI-Editor
============================================================

[SUGGESTED TITLES]
1. {topic} - Real Monthly Profit & Ground Reality Breakdown!
2. How Much Profit Does a {topic.split()[0]} Business ACTUALLY Make? (Real Calculations)
3. The Truth About {topic}: Setup Costs, Monthly Opex & Real Take-Home Cash

------------------------------------------------------------
[DESCRIPTION & CHAPTER TIMESTAMPS]
------------------------------------------------------------
Social media lo viral ayye claims nijamena? Ee video lo {topic} unit economics, initial investment (Capex), monthly fixed expenses, and actual in-hand net profit ni complete ga calculate chesam.

📌 CHAPTER TIMESTAMPS:
{chr(10).join(chapters_text)}

📊 BUSINESS METRICS SUMMARY:
• Total Setup Investment (Capex): {model.formatted_capex}
• Monthly Gross Billing: {model.formatted_gross_revenue}
• Monthly Fixed & Variable Opex: {model.formatted_opex}
• Net In-Hand Monthly Profit: {model.formatted_net_profit}
• Net Margin: {model.net_margin_percentage}%
• Expected Payback Period: ~{model.payback_period_months} Months
• Risk Level: {model.risk_level}

💡 VERDICT & RECOMMENDATION:
{model.verdict}

🔔 Subscribe to the channel for more transparent, real-world business case studies & startup math in simple Telugu!

------------------------------------------------------------
[SEO TAGS & KEYWORDS]
------------------------------------------------------------
{topic}, {topic} profit, {topic} franchise cost, business case study telugu, franchise breakdown, unit economics telugu, startup calculations, small business ideas telugu, nihar explains style, business math, profitable business ideas india
"""
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        return output_file
