import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path


def escape_ffmetadata(value: str) -> str:
    """按 FFMETADATA1 规范转义特殊字符。"""
    for ch in ("\\", "=", ";", "#", "\n"):
        if ch == "\n":
            value = value.replace(ch, " ")
        else:
            value = value.replace(ch, "\\" + ch)
    return value


def run_checked(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Command failed ({res.returncode}): {' '.join(cmd)}\n{res.stderr}\n{res.stdout}")
    return res


def main():
    parser = argparse.ArgumentParser(description="Losslessly inject FFmpeg chapter bookmarks from timeline-meta.json into MP4.")
    parser.add_argument("video_dir", help="Video project directory containing timeline-meta.json and MP4")
    parser.add_argument("--input", default="out.mp4", help="Input MP4 filename inside video_dir (default: out.mp4)")
    args = parser.parse_args()

    video_dir = Path(args.video_dir).resolve()
    meta_path = video_dir / "timeline-meta.json"
    mp4_path = video_dir / args.input
    if not meta_path.exists():
        raise FileNotFoundError(f"timeline-meta.json not found in {video_dir}")
    if not mp4_path.exists():
        raise FileNotFoundError(f"MP4 file not found: {mp4_path}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    scenes = meta.get("scenes", [])
    if not scenes:
        raise ValueError("No scenes found in timeline-meta.json")

    lines = [";FFMETADATA1"]
    for idx, sc in enumerate(scenes):
        start_ms = int(round(float(sc["start"]) * 1000))
        if idx < len(scenes) - 1:
            end_ms = int(round(float(scenes[idx + 1]["start"]) * 1000))
        else:
            end_ms = int(round((float(sc["start"]) + float(sc["duration"])) * 1000))
        title = escape_ffmetadata(sc.get("title", sc["id"]))
        lines.extend([
            "[CHAPTER]",
            "TIMEBASE=1/1000",
            f"START={start_ms}",
            f"END={end_ms}",
            f"title={title}",
        ])

    out_tmp = mp4_path.with_name(f"{mp4_path.stem}.chapters{mp4_path.suffix}")
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as tf:
        tf.write("\n".join(lines) + "\n")
        chapters_file = Path(tf.name)

    try:
        run_checked([
            "ffmpeg", "-y",
            "-i", str(mp4_path),
            "-i", str(chapters_file),
            "-map", "0",
            "-map_metadata", "1",
            "-map_chapters", "1",
            "-c", "copy",
            "-movflags", "+faststart",
            str(out_tmp),
        ])
    finally:
        chapters_file.unlink(missing_ok=True)

    probe_res = run_checked([
        "ffprobe", "-v", "error",
        "-show_chapters",
        "-of", "json",
        str(out_tmp),
    ])
    chapters = json.loads(probe_res.stdout).get("chapters", [])
    if len(chapters) != len(scenes):
        raise RuntimeError(f"Chapter count mismatch: expected {len(scenes)}, got {len(chapters)}")

    try:
        os.replace(out_tmp, mp4_path)
        target_path = mp4_path
    except PermissionError as exc:
        print(f"[warn] {mp4_path} 可能正被播放器占用，无法直接覆盖（{exc}）。")
        print(f"[warn] 带章节的版本已保存在：{out_tmp}")
        target_path = out_tmp

    print(f"Chapters written ({len(chapters)} chapters) -> {target_path}:")
    for ch in chapters:
        title = ch.get("tags", {}).get("title", "")
        print(f"  - [{ch['start_time']}s ~ {ch['end_time']}s] {title}")


if __name__ == "__main__":
    main()
