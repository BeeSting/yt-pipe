#!/usr/bin/env python3
"""Batch generate multiple artifact types from a NotebookLM notebook.

Generates multiple deliverable types (audio, study-guide, quiz, etc.) from a
single notebook, waits for completion, and downloads all artifacts.

Usage:
    python batch_generate.py --notebook-id ID --types audio study-guide quiz --output-dir ./output/
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path


# Map friendly type names to notebooklm CLI commands and download info
TYPE_CONFIG = {
    "audio": {
        "generate": ["generate", "audio"],
        "download": ["download", "audio"],
        "ext": ".mp3",
        "timeout": 1200,
    },
    "video": {
        "generate": ["generate", "video"],
        "download": ["download", "video"],
        "ext": ".mp4",
        "timeout": 2700,
    },
    "study-guide": {
        "generate": ["generate", "report", "--format", "study-guide"],
        "download": ["download", "report"],
        "ext": ".md",
        "timeout": 900,
    },
    "briefing": {
        "generate": ["generate", "report", "--format", "briefing-doc"],
        "download": ["download", "report"],
        "ext": ".md",
        "timeout": 900,
    },
    "faq": {
        "generate": ["generate", "report", "--format", "briefing-doc", "--append", "Format as FAQ with questions and detailed answers"],
        "download": ["download", "report"],
        "ext": ".md",
        "timeout": 900,
    },
    "quiz": {
        "generate": ["generate", "quiz"],
        "download": ["download", "quiz", "--format", "markdown"],
        "ext": ".md",
        "timeout": 900,
    },
    "flashcards": {
        "generate": ["generate", "flashcards"],
        "download": ["download", "flashcards", "--format", "markdown"],
        "ext": ".md",
        "timeout": 900,
    },
    "infographic": {
        "generate": ["generate", "infographic"],
        "download": ["download", "infographic"],
        "ext": ".png",
        "timeout": 900,
    },
    "slide-deck": {
        "generate": ["generate", "slide-deck"],
        "download": ["download", "slide-deck", "--format", "pptx"],
        "ext": ".pptx",
        "timeout": 900,
    },
    "mind-map": {
        "generate": ["generate", "mind-map"],
        "download": ["download", "mind-map"],
        "ext": ".json",
        "timeout": 120,  # Sync/instant
        "no_retry": True,
    },
    "data-table": {
        "generate": ["generate", "data-table"],
        "download": ["download", "data-table"],
        "ext": ".csv",
        "timeout": 900,
    },
    "timeline": {
        "generate": ["generate", "report", "--format", "custom", "--append", "Create a detailed chronological timeline"],
        "download": ["download", "report"],
        "ext": ".md",
        "timeout": 900,
    },
}


def run_notebooklm(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess:
    """Run notebooklm CLI."""
    cmd = ["notebooklm"] + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def generate_artifact(artifact_type: str, notebook_id: str, retry: int = 3) -> str | None:
    """Generate an artifact and return task_id."""
    config = TYPE_CONFIG[artifact_type]
    args = config["generate"] + ["--json", "--notebook", notebook_id]
    if not config.get("no_retry"):
        args.extend(["--retry", str(retry)])

    result = run_notebooklm(args, timeout=120)

    if result.returncode != 0:
        print(f"    Error: {result.stderr.strip()[:200]}", file=sys.stderr)
        return None

    try:
        data = json.loads(result.stdout)
        # Sync commands (mind-map) return result directly, not a task_id
        if "mind_map" in data or "note_id" in data:
            return "sync_complete"
        return data.get("task_id") or data.get("artifact_id") or data.get("id")
    except json.JSONDecodeError:
        # Some commands may not return JSON even with --json
        if result.stdout.strip():
            return "unknown"
        return None


def wait_for_artifact(artifact_id: str, notebook_id: str, timeout: int) -> bool:
    """Wait for an artifact to complete."""
    if artifact_id == "sync_complete":
        return True  # Already completed synchronously

    if artifact_id == "unknown":
        # Can't wait for unknown ID, just pause
        time.sleep(10)
        return True

    args = ["artifact", "wait", artifact_id, "-n", notebook_id, "--timeout", str(timeout)]
    result = run_notebooklm(args, timeout=timeout + 30)

    return result.returncode == 0


def download_artifact(artifact_type: str, output_path: str, notebook_id: str, artifact_id: str | None = None) -> bool:
    """Download a generated artifact."""
    config = TYPE_CONFIG[artifact_type]
    args = config["download"] + [output_path, "-n", notebook_id]
    if artifact_id and artifact_id not in ("unknown", "sync_complete"):
        args.extend(["-a", artifact_id])

    result = run_notebooklm(args, timeout=120)
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="Batch generate NotebookLM artifacts")
    parser.add_argument("--notebook-id", required=True, help="Notebook ID")
    parser.add_argument(
        "--types", nargs="+", required=True,
        choices=list(TYPE_CONFIG.keys()),
        help="Artifact types to generate"
    )
    parser.add_argument("--output-dir", "-o", default="./output", help="Output directory (default: ./output)")
    parser.add_argument("--retry", type=int, default=3, help="Retry count for generation (default: 3)")
    parser.add_argument("--no-download", action="store_true", help="Generate only, skip download")
    parser.add_argument("--no-wait", action="store_true", help="Don't wait for completion")

    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Set notebook context
    run_notebooklm(["use", args.notebook_id])

    results = {}
    print(f"Generating {len(args.types)} artifact types from notebook {args.notebook_id[:12]}...")
    print(f"Output directory: {output_dir}\n")

    # Phase 1: Start all generations
    print("Phase 1: Starting generation...")
    for artifact_type in args.types:
        print(f"  Generating: {artifact_type}...")
        task_id = generate_artifact(artifact_type, args.notebook_id, args.retry)
        if task_id:
            results[artifact_type] = {"task_id": task_id, "status": "generating"}
            print(f"    → Started (task: {task_id[:12] if task_id != 'unknown' else 'unknown'}...)")
        else:
            results[artifact_type] = {"task_id": None, "status": "failed"}
            print(f"    → Failed to start")
        time.sleep(2)  # Small delay between generations

    if args.no_wait:
        print("\n--no-wait specified. Generation started but not waiting for completion.")
        print("Check status with: notebooklm artifact list")
        print_summary(results, output_dir)
        return

    # Phase 2: Wait for completion
    print("\nPhase 2: Waiting for completion...")
    for artifact_type, info in results.items():
        if info["status"] == "failed":
            continue

        task_id = info["task_id"]
        config = TYPE_CONFIG[artifact_type]
        timeout = config["timeout"]

        print(f"  Waiting for {artifact_type} (timeout: {timeout}s)...")
        success = wait_for_artifact(task_id, args.notebook_id, timeout)

        if success:
            results[artifact_type]["status"] = "completed"
            print(f"    → Completed")
        else:
            results[artifact_type]["status"] = "timeout"
            print(f"    → Timeout or error (may still be processing)")

    if args.no_download:
        print("\n--no-download specified. Skipping downloads.")
        print_summary(results, output_dir)
        return

    # Phase 3: Download
    print("\nPhase 3: Downloading artifacts...")
    for artifact_type, info in results.items():
        if info["status"] not in ("completed", "timeout"):
            continue

        config = TYPE_CONFIG[artifact_type]
        output_file = str(output_dir / f"{artifact_type}{config['ext']}")

        print(f"  Downloading {artifact_type} → {output_file}...")
        success = download_artifact(artifact_type, output_file, args.notebook_id, info.get("task_id"))

        if success and os.path.exists(output_file):
            size = os.path.getsize(output_file)
            results[artifact_type]["status"] = "downloaded"
            results[artifact_type]["file"] = output_file
            results[artifact_type]["size"] = size
            print(f"    → Downloaded ({size:,} bytes)")
        else:
            print(f"    → Download failed")

    print_summary(results, output_dir)


def print_summary(results: dict, output_dir: Path):
    """Print final summary."""
    print(f"\n{'='*60}")
    print("Summary:")
    print(f"{'='*60}")

    for artifact_type, info in results.items():
        status = info["status"]
        if status == "downloaded":
            size = info.get("size", 0)
            print(f"  ✓ {artifact_type:<15} → {info['file']} ({size:,} bytes)")
        elif status == "completed":
            print(f"  ✓ {artifact_type:<15} → completed (not downloaded)")
        elif status == "generating":
            print(f"  ⟳ {artifact_type:<15} → still generating")
        elif status == "timeout":
            print(f"  ⏱ {artifact_type:<15} → timeout (check artifact list)")
        else:
            print(f"  ✗ {artifact_type:<15} → failed")

    downloaded = sum(1 for r in results.values() if r["status"] == "downloaded")
    total = len(results)
    print(f"\n  {downloaded}/{total} artifacts downloaded to {output_dir}")


if __name__ == "__main__":
    main()
