#!/usr/bin/env python3
"""Find and render the manim scripts that are marked for rendering.

A script opts in with a module-level line:

    __manim__ = "render"

Usage:

    render_marked.py list   [--since REF] [--head REF]
    render_marked.py render [--since REF] [--head REF] [--quality h] [--out rendered]

Without --since every marked script is selected. With --since only the marked
scripts that changed between REF and --head (default HEAD) are selected; a
script also counts as changed when a local module it imports changed.

Scenes are the top-level classes that define ``construct`` themselves, rendered
in the order they appear in the file. Base classes without ``construct`` are
skipped. Each scene gives its own clip, and the clips of one script are also
joined into a single video named after the script.

Only the standard library is used here, and scripts are parsed, never imported,
so ``list`` works without manim installed. ``render`` needs to be run with a
Python that has manim.
"""

from __future__ import annotations

import argparse
import ast
import io
import os
import shutil
import subprocess
import sys
from pathlib import Path

MARKER_NAME = "__manim__"
MARKER_VALUE = "render"

ROOT = Path(
    subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=Path(__file__).resolve().parent,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
)


def log(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


_trees: dict[Path, ast.Module | None] = {}


def parse(path: Path) -> ast.Module | None:
    if path not in _trees:
        try:
            _trees[path] = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, SyntaxError, UnicodeDecodeError) as error:
            log(f"warning: cannot parse {path.relative_to(ROOT)}: {error}")
            _trees[path] = None
    return _trees[path]


def is_marked(tree: ast.Module) -> bool:
    for node in tree.body:
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        named = any(isinstance(t, ast.Name) and t.id == MARKER_NAME for t in targets)
        if named and isinstance(value, ast.Constant) and value.value == MARKER_VALUE:
            return True
    return False


def scene_names(tree: ast.Module) -> list[str]:
    return [
        node.name
        for node in tree.body
        if isinstance(node, ast.ClassDef)
        and any(
            isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "construct"
            for item in node.body
        )
    ]


def module_files(base: Path, dotted: str) -> list[Path]:
    """Files inside the repo that importing ``dotted`` from ``base`` would load."""
    found = []
    current = base
    parts = dotted.split(".") if dotted else []
    for index, part in enumerate(parts):
        package = current / part
        if (package / "__init__.py").is_file():
            found.append(package / "__init__.py")
        if index == len(parts) - 1 and (current / f"{part}.py").is_file():
            found.append(current / f"{part}.py")
        current = package
    return found


def local_imports(path: Path, tree: ast.Module, script_dir: Path) -> set[Path]:
    found: set[Path] = set()
    # manim puts the rendered script's folder on sys.path, for the script and
    # for everything it imports; the repo root covers PYTHONPATH=. setups.
    bases = [script_dir, ROOT]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                for base in bases:
                    found.update(module_files(base, alias.name))
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                start = path.parent
                for _ in range(node.level - 1):
                    start = start.parent
                starts = [start]
            else:
                starts = bases
            for base in starts:
                found.update(module_files(base, module))
                # "from pkg import name" may import the submodule pkg.name
                for alias in node.names:
                    dotted = f"{module}.{alias.name}" if module else alias.name
                    found.update(module_files(base, dotted))
    return {p.resolve() for p in found if ROOT in p.resolve().parents}


def dependency_closure(path: Path) -> set[Path]:
    """The script plus every repo-local module it imports, directly or not."""
    seen: set[Path] = set()
    stack = [path.resolve()]
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        tree = parse(current)
        if tree is not None:
            stack.extend(local_imports(current, tree, path.resolve().parent))
    return seen


def marked_scripts() -> list[Path]:
    # Tracked files plus untracked ones that are not ignored, so new scripts
    # are found locally before their first commit and .venv is never walked.
    listing = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "*.py")
    scripts = []
    for name in sorted(set(filter(None, listing.stdout.split("\0")))):
        path = ROOT / name
        if not path.is_file():
            continue
        tree = parse(path)
        if tree is not None and is_marked(tree):
            scripts.append(path)
    return scripts


def changed_paths(since: str, head: str) -> set[Path] | None:
    """Paths changed between two commits, or None when they cannot be compared."""
    for ref in (since, head):
        if set(ref) <= {"0"} or git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode:
            log(f"note: cannot resolve '{ref}' (new branch or force push?)")
            return None
    diff = git("diff", "--name-only", "--no-renames", "-z", since, head)
    if diff.returncode:
        log(f"note: git diff failed: {diff.stderr.strip()}")
        return None
    return {(ROOT / name).resolve() for name in diff.stdout.split("\0") if name}


def select(since: str | None, head: str) -> list[Path]:
    scripts = marked_scripts()
    if since is None:
        log(f'selecting all {len(scripts)} script(s) marked {MARKER_NAME} = "{MARKER_VALUE}"')
        return scripts
    changed = changed_paths(since, head)
    if changed is None:
        log(f"selecting all {len(scripts)} marked script(s) instead")
        return scripts
    selected = [s for s in scripts if dependency_closure(s) & changed]
    log(f"{len(selected)} of {len(scripts)} marked script(s) changed since {since[:12]}")
    return selected


def final_outputs(media_dir: Path, stem: str) -> list[Path]:
    videos = (media_dir / "videos" / stem).glob("*/*.mp4")  # skips partial_movie_files/
    images = (media_dir / "images" / stem).glob("*.png")
    return sorted([*videos, *images])


def join_clips(clips: list[Path], output: Path) -> None:
    """Concatenate video clips without re-encoding, the way manim joins its own
    partial movie files. Video only: an audio track would be dropped."""
    import av  # installed with manim; imported here so "list" needs no packages

    manifest = "".join(f"file 'file:{clip.as_posix()}'\n" for clip in clips)
    source = av.open(io.BytesIO(manifest.encode("utf-8")), format="concat", options={"safe": "0", "an": "1"})
    source_stream = source.streams.video[0]
    target = av.open(str(output), mode="w")
    target_stream = target.add_stream_from_template(template=source_stream)
    for packet in source.demux(source_stream):
        if packet.dts is None:  # flushing packet
            continue
        packet.dts = None  # not monotonic across clips; libav recomputes it
        packet.stream = target_stream
        target.mux(packet)
    source.close()
    target.close()


def render(script: Path, quality: str, out: Path) -> list[Path] | None:
    relative = script.relative_to(ROOT)
    tree = parse(script)
    scenes = scene_names(tree) if tree is not None else []
    if not scenes:
        log(f"error: {relative} has no top-level class that defines construct()")
        return None

    # One media folder per script, so scripts with the same file name never collide.
    media_dir = ROOT / "media" / relative.with_suffix("")
    for stale in final_outputs(media_dir, script.stem):
        stale.unlink()

    log(f"\n=== {relative}: {', '.join(scenes)}")
    command = [
        sys.executable, "-m", "manim", "render", f"-q{quality}",
        "--media_dir", str(media_dir), str(script), *scenes,
    ]  # fmt: skip
    if subprocess.run(command, cwd=ROOT).returncode:
        log(f"error: rendering {relative} failed")
        return None

    destination = out / relative.with_suffix("")
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    files = [Path(shutil.copy2(f, destination / f.name)) for f in final_outputs(media_dir, script.stem)]

    # One video per script: the scene clips joined in file order, next to the
    # folder with the individual clips. Scenes without animation give a PNG
    # and are not part of it.
    clips = [destination / f"{scene}.mp4" for scene in scenes]
    clips = [clip for clip in clips if clip.is_file()]
    if clips:
        joined = destination.with_suffix(".mp4")
        join_clips(clips, joined)
        files.append(joined)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("command", choices=["list", "render"])
    parser.add_argument("--since", help="only scripts changed since this commit (default: all marked)")
    parser.add_argument("--head", default="HEAD", help="end of the compared range (default: HEAD)")
    parser.add_argument("--quality", default="h", choices=["l", "m", "h", "p", "k"], help="manim -q value")
    parser.add_argument("--out", default="rendered", help="folder that receives the finished files")
    args = parser.parse_args()

    scripts = select(args.since or None, args.head)

    if args.command == "list":
        for script in scripts:
            print(script.relative_to(ROOT).as_posix())
        return 0

    out = (ROOT / args.out).resolve()
    summary = []
    failed = []
    for script in scripts:
        relative = script.relative_to(ROOT).as_posix()
        files = render(script, args.quality, out)
        if files is None:
            failed.append(relative)
            summary.append(f"- :x: `{relative}` failed")
        else:
            names = ", ".join(f"`{f.name}`" for f in files) or "no output files"
            summary.append(f"- `{relative}`: {names}")

    log(f"\nrendered {len(scripts) - len(failed)} script(s), {len(failed)} failed")
    for relative in failed:
        log(f"  failed: {relative}")
    if os.environ.get("GITHUB_STEP_SUMMARY") and summary:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write("### Rendered manim scripts\n\n" + "\n".join(summary) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
