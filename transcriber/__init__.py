"""Offline transcription toolkit for recorded meetings."""

from importlib import metadata

def get_version() -> str:
    try:
        return metadata.version("transcriber")
    except metadata.PackageNotFoundError:
        return "0.1.0"

__all__ = ["get_version"]
