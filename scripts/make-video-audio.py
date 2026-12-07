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


def normalize_for_tts(text: str) -> str:
    return _PRON_PATTERN.sub(lambda m: TTS_PRONUNCIATION_MAP[m.group(1)], text)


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


def main():
    parser = argparse.ArgumentParser(description="Generate edge_tts voiceover & HyperFrames timeline metadata.")
    parser.add_argument("video_dir", help="Path to video project directory containing narration.json")
    parser.add_argument("--voice", default=None, help=f"Override TTS voice (default from JSON or {DEFAULT_VOICE})")
    parser.add_argument("--rate", default=None, help="Override TTS rate (default from JSON or +20%%)")
    parser.add_argument("--proxy", default=DEFAULT_PROXY, help=f"HTTP proxy for edge_tts (default {DEFAULT_PROXY})")
    args = parser.parse_args()

    video_dir = Path(args.video_dir).resolve()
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

    scenes_meta = []
    captions = []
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
                spoken_text = normalize_for_tts(line_text)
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

    print(f"Generated voiceover & timeline-meta.json (total={meta['total_duration']}s):")
    for s in scenes_meta:
        print(f"  - {s['id']}: start={s['start']}s dur={s['duration']}s (audio={s['audio_duration']}s @ {s['audio_start']}s) | {s['title']}")


if __name__ == "__main__":
    main()
