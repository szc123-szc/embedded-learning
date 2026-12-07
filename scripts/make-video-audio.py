import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_VOICE = "zh-CN-YunxiNeural"
DEFAULT_RATE = "+20%"
DEFAULT_PROXY = "http://127.0.0.1:1088"
SENTENCE_GAP_SEC = 0.25

# 嵌入式专业术语读音字典：字幕保持规范英文写法，喂给 TTS 时自动替换为地道中文读法
TTS_PRONUNCIATION_MAP = {
    "I2C": "I方C",
    "I²C": "I方C",
    "STM32": "S T M 三二",
    "P-MOS": "P 莫斯",
    "N-MOS": "N 莫斯",
    "MOS": "莫斯",
    "SetBits": "Set Bits",
    "ResetBits": "Reset Bits",
    "SysTick": "Sys Tick",
    "FreeRTOS": "Free R T O S",
    "GPIOA": "G P I O A",
    "GPIOB": "G P I O B",
    "GPIOC": "G P I O C",
    "GPIO": "G P I O",
    "USART": "U S A R T",
    "UART": "U A R T",
    "BSRR": "B S R R",
    "NVIC": "N V I C",
    "EXTI": "E X T I",
    "MQTT": "M Q T T",
    "OLED": "O L E D",
    "ODR": "O D R",
    "IDR": "I D R",
    "CRL": "C R L",
    "CRH": "C R H",
    "RCC": "R C C",
    "LED": "L E D",
    "SPI": "S P I",
    "DMA": "D M A",
    "PWM": "P W M",
    "ADC": "A D C",
    "IAP": "I A P",
    "SPL": "S P L",
    "HAL": "H A L",
}
_PRON_TERMS = sorted(TTS_PRONUNCIATION_MAP.keys(), key=len, reverse=True)
_PRON_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(" + "|".join(re.escape(t) for t in _PRON_TERMS) + r")(?![A-Za-z0-9])"
)


def normalize_for_tts_with_log(text: str):
    """返回 (替换后的口播文本, 去重的 [(原词, 读音), ...] 列表)。"""
    hits = []
    seen = set()

    def _rep(match):
        orig = match.group(1)
        spoken = TTS_PRONUNCIATION_MAP[orig]
        if orig not in seen:
            seen.add(orig)
            hits.append((orig, spoken))
        return spoken

    return _PRON_PATTERN.sub(_rep, text), hits


def normalize_for_tts(text: str) -> str:
    spoken, _ = normalize_for_tts_with_log(text)
    return spoken


def run_checked(cmd, env=None):
    res = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr}\n{res.stdout}")
    return res


def probe_duration(media_path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(media_path),
    ]
    res = run_checked(cmd)
    return float(res.stdout.strip())


def synth_edge_tts(text: str, out_mp3: Path, voice: str, rate: str, proxy: str):
    base_cmd = [
        sys.executable, "-m", "edge_tts",
        "--text", text,
        "--voice", voice,
        "--rate", rate,
        "--write-media", str(out_mp3),
    ]
    if proxy:
        try:
            run_checked(base_cmd + ["--proxy", proxy])
            if out_mp3.exists() and out_mp3.stat().st_size > 0:
                return
        except Exception as exc:
            print(f"[warn] edge_tts proxy failed ({exc}), retrying direct...", file=sys.stderr)

    clean_env = os.environ.copy()
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        clean_env.pop(k, None)
    run_checked(base_cmd, env=clean_env)
    if not out_mp3.exists() or out_mp3.stat().st_size == 0:
        raise RuntimeError(f"edge_tts produced empty file: {out_mp3}")


def concat_with_gaps(seg_files, gap_sec: float, out_mp3: Path):
    if len(seg_files) == 1:
        shutil.copy2(seg_files[0], out_mp3)
        return

    cmd = ["ffmpeg", "-y"]
    for f in seg_files:
        cmd.extend(["-i", str(f)])

    filter_parts = []
    concat_inputs = []
    for idx in range(len(seg_files)):
        if idx < len(seg_files) - 1:
            filter_parts.append(f"[{idx}:a]apad=pad_dur={gap_sec:.3f}[a{idx}]")
            concat_inputs.append(f"[a{idx}]")
        else:
            concat_inputs.append(f"[{idx}:a]")

    filter_parts.append(f"{''.join(concat_inputs)}concat=n={len(seg_files)}:v=0:a=1[outa]")
    filter_complex = ";".join(filter_parts)

    cmd.extend([
        "-filter_complex", filter_complex,
        "-map", "[outa]",
        "-ar", "24000",
        "-ac", "1",
        "-b:a", "128k",
        str(out_mp3),
    ])
    run_checked(cmd)


def generate_sfx(video_dir: Path):
    """使用本地 ffmpeg lavfi 合成 3 个轻柔无版权提示音，输出至 assets/sfx/。"""
    sfx_dir = video_dir / "assets" / "sfx"
    sfx_dir.mkdir(parents=True, exist_ok=True)
    specs = {
        "whoosh.mp3": "sine=frequency=520:sample_rate=24000:duration=0.22,afade=t=in:st=0:d=0.04,afade=t=out:st=0.06:d=0.16,volume=0.16",
        "pop.mp3": "sine=frequency=880:sample_rate=24000:duration=0.18,afade=t=in:st=0:d=0.01,afade=t=out:st=0.03:d=0.15,volume=0.18",
        "alert.mp3": "sine=frequency=320:sample_rate=24000:duration=0.28,afade=t=in:st=0:d=0.02,afade=t=out:st=0.14:d=0.14,volume=0.20",
    }
    created = []
    for name, af in specs.items():
        out_path = sfx_dir / name
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", af.split(",", 1)[0],
            "-af", af.split(",", 1)[1],
            "-ar", "24000",
            "-ac", "1",
            "-b:a", "128k",
            str(out_path),
        ]
        run_checked(cmd)
        created.append(f"assets/sfx/{name}")
    return created


def build_preview_voice(video_dir: Path, scenes_meta, lead_in: float, pad_sec: float) -> Path:
    """按实际场景静音留白拼接整片试听音频 preview-voice.mp3。"""
    preview_path = video_dir / "preview-voice.mp3"
    cmd = ["ffmpeg", "-y"]
    filter_parts = []
    concat_inputs = []

    for idx, sc in enumerate(scenes_meta):
        mp3_file = video_dir / sc["audio_src"]
        cmd.extend(["-i", str(mp3_file)])
        if lead_in > 0:
            filter_parts.append(f"aevalsrc=0:s=24000:c=mono:d={lead_in:.3f}[pre{idx}]")
            concat_inputs.append(f"[pre{idx}]")
        filter_parts.append(f"[{idx}:a]apad=pad_dur={pad_sec:.3f}[body{idx}]")
        concat_inputs.append(f"[body{idx}]")

    filter_parts.append(f"{''.join(concat_inputs)}concat=n={len(concat_inputs)}:v=0:a=1[outa]")
    cmd.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", "[outa]",
        "-ar", "24000",
        "-ac", "1",
        "-b:a", "128k",
        str(preview_path),
    ])
    run_checked(cmd)
    return preview_path


def format_srt_time(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    h = ms_total // 3600000
    m = (ms_total % 3600000) // 60000
    s = (ms_total % 60000) // 1000
    ms = ms_total % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def copy_chinese_fonts(video_dir: Path):
    fonts_dir = video_dir / "assets" / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    win_fonts = Path(r"C:\Windows\Fonts")
    copied = []
    for fname in ("Deng.ttf", "Dengb.ttf"):
        src = win_fonts / fname
        dst = fonts_dir / fname
        if src.exists():
            if not dst.exists() or dst.stat().st_size != src.stat().st_size:
                shutil.copy2(src, dst)
            copied.append(f"assets/fonts/{fname}")
    return copied


def sync_topic_images(video_dir: Path):
    """若上级知识点目录存在 images/，将其中的图片同步到 video/assets/images/。"""
    src_dir = video_dir.parent / "images"
    if not src_dir.is_dir():
        return []
    dst_dir = video_dir / "assets" / "images"
    dst_dir.mkdir(parents=True, exist_ok=True)
    synced = []
    for img in sorted(src_dir.iterdir()):
        if img.is_file() and img.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            dst = dst_dir / img.name
            if not dst.exists() or dst.stat().st_size != img.stat().st_size:
                shutil.copy2(img, dst)
            synced.append(f"assets/images/{img.name}")
    return synced


def main():
    parser = argparse.ArgumentParser(description="Generate edge_tts voiceover, SFX, preview audio & HyperFrames timeline metadata.")
    parser.add_argument("video_dir", help="Path to video project directory")
    parser.add_argument("--voice", default=None, help=f"Override TTS voice (default from JSON or {DEFAULT_VOICE})")
    parser.add_argument("--rate", default=None, help="Override TTS rate (default from JSON or +20%%)")
    parser.add_argument("--proxy", default=DEFAULT_PROXY, help=f"HTTP proxy for edge_tts (default {DEFAULT_PROXY})")
    parser.add_argument("--only-sfx", action="store_true", help="Only generate assets/sfx/*.mp3 without running TTS")
    parser.add_argument("--no-preview", action="store_true", help="Skip generating preview-voice.mp3")
    args = parser.parse_args()

    video_dir = Path(args.video_dir).resolve()
    sfx_files = generate_sfx(video_dir)
    if args.only_sfx:
        print("Generated local SFX:", ", ".join(sfx_files))
        return

    narration_path = video_dir / "narration.json"
    if not narration_path.exists():
        raise FileNotFoundError(f"narration.json not found in {video_dir}")

    data = json.loads(narration_path.read_text(encoding="utf-8"))
    voice = args.voice or data.get("voice", DEFAULT_VOICE)
    rate = args.rate or data.get("rate", DEFAULT_RATE)
    pad_sec = float(data.get("pad_sec", 0.6))
    lead_in = float(data.get("lead_in_sec", 0.35))

    audio_dir = video_dir / "assets" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    fonts = copy_chinese_fonts(video_dir)
    topic_images = sync_topic_images(video_dir)

    scenes_meta = []
    captions = []
    pron_summary = []
    pron_seen = set()
    cur_t = 0.0
    cap_idx = 0

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for s_idx, scene in enumerate(data["scenes"]):
            sid = scene["id"]
            title = scene.get("title", sid)
            lines = [line.strip() for line in scene.get("lines", []) if line.strip()]
            if not lines:
                raise ValueError(f"Scene {sid} has no narration lines.")

            seg_files = []
            seg_durs = []
            for l_idx, line_text in enumerate(lines):
                seg_path = tmp / f"{sid}_{l_idx:02d}.mp3"
                spoken_text, hits = normalize_for_tts_with_log(line_text)
                for orig, spoken in hits:
                    if orig not in pron_seen:
                        pron_seen.add(orig)
                        pron_summary.append((orig, spoken))
                print(f"  [TTS {sid}#{l_idx:02d}] {spoken_text}")
                synth_edge_tts(spoken_text, seg_path, voice, rate, args.proxy)
                dur = probe_duration(seg_path)
                seg_files.append(seg_path)
                seg_durs.append(dur)

            out_scene_mp3 = audio_dir / f"{sid}.mp3"
            concat_with_gaps(seg_files, SENTENCE_GAP_SEC, out_scene_mp3)
            audio_dur = round(probe_duration(out_scene_mp3), 3)
            scene_dur = round(lead_in + audio_dur + pad_sec, 2)
            scene_start = round(cur_t, 2)
            audio_start = round(scene_start + lead_in, 3)

            line_t = audio_start
            scene_lines_meta = []
            for l_idx, (line_text, seg_d) in enumerate(zip(lines, seg_durs)):
                c_start = round(line_t, 3)
                c_end = round(line_t + seg_d, 3)
                cap_entry = {
                    "id": f"cap-{cap_idx:02d}",
                    "scene_id": sid,
                    "text": line_text,
                    "start": c_start,
                    "end": c_end,
                }
                captions.append(cap_entry)
                scene_lines_meta.append({
                    "text": line_text,
                    "local_start": round(c_start - scene_start, 3),
                    "local_end": round(c_end - scene_start, 3),
                })
                line_t += seg_d + (SENTENCE_GAP_SEC if l_idx < len(lines) - 1 else 0.0)
                cap_idx += 1

            scenes_meta.append({
                "id": sid,
                "title": title,
                "start": scene_start,
                "duration": scene_dur,
                "mid": round(scene_start + scene_dur / 2.0, 2),
                "audio_src": f"assets/audio/{sid}.mp3",
                "audio_start": round(audio_start, 2),
                "audio_duration": round(audio_dur, 2),
                "lines": scene_lines_meta,
            })
            cur_t = round(scene_start + scene_dur, 2)

    meta = {
        "voice": voice,
        "rate": rate,
        "total_duration": round(cur_t, 2),
        "fonts": fonts,
        "images": topic_images,
        "sfx": sfx_files,
        "scenes": scenes_meta,
        "captions": captions,
    }
    meta_path = video_dir / "timeline-meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    srt_lines = []
    for i, c in enumerate(captions, start=1):
        srt_lines.append(f"{i}")
        srt_lines.append(f"{format_srt_time(c['start'])} --> {format_srt_time(c['end'])}")
        srt_lines.append(c["text"])
        srt_lines.append("")
    (video_dir / "subtitles.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    if not args.no_preview:
        preview_path = build_preview_voice(video_dir, scenes_meta, lead_in, pad_sec)
        print(f"Preview audio ready: {preview_path}")

    print("\n=== 术语读音替换清单 ===")
    if pron_summary:
        for orig, spoken in pron_summary:
            print(f"  {orig} -> {spoken}")
    else:
        print("  (本次口播未触发专业词替换)")

    print(f"\nGenerated voiceover, SFX & timeline-meta.json (total={meta['total_duration']}s):")
    for s in scenes_meta:
        print(f"  - {s['id']}: start={s['start']}s dur={s['duration']}s (audio={s['audio_duration']}s @ {s['audio_start']}s) | {s['title']}")


if __name__ == "__main__":
    main()
