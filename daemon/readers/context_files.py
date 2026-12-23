"""Read operator-selected reference files for one public workflow."""

from pathlib import Path

MAX_CONTEXT_FILES = 4
MAX_CONTEXT_FILE_BYTES = 8 * 1024


def load_context_files(matter_dir: str, paths: list[str]) -> dict[str, str]:
    if not isinstance(paths, list) or len(paths) > MAX_CONTEXT_FILES:
        raise ValueError(f"context_files must be a list of up to {MAX_CONTEXT_FILES} paths.")

    root = Path(matter_dir).resolve() / "context"
    sources = {}
    for name in paths:
        if not isinstance(name, str) or any(char in name for char in ("\\", "\0", ":")):
            raise ValueError("Each context file must have a relative text file path.")
        relative = Path(name)
        if (
            relative.is_absolute()
            or any(part.startswith(".") for part in relative.parts)
            or relative.suffix.lower() not in {".md", ".txt"}
        ):
            raise ValueError("Context files must be visible .md or .txt paths under context/.")

        path = root / relative
        label = f"context/{relative.as_posix()}"
        if label in sources:
            raise ValueError(f"Duplicate context file {label!r}.")
        try:
            # Require a regular file at the declared path. This also rejects
            # paths that resolve through symlinks, including a symlinked root.
            resolved = path.resolve(strict=True)
            if resolved != path or not resolved.is_file():
                raise ValueError(f"Context file {label!r} must be a regular file without symlinks.")
            with resolved.open("rb") as handle:
                content = handle.read(MAX_CONTEXT_FILE_BYTES + 1)
        except (OSError, RuntimeError) as exc:
            raise ValueError(f"Could not read context file {label!r}.") from exc
        if len(content) > MAX_CONTEXT_FILE_BYTES:
            raise ValueError(f"Context file {label!r} exceeds {MAX_CONTEXT_FILE_BYTES} bytes.")
        try:
            sources[label] = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"Context file {label!r} must use UTF-8.") from exc

    return sources
