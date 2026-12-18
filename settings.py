from dataclasses import dataclass, asdict, fields
from pathlib import Path
import json, os, sys

CURRENT_SCHEMA = 1

@dataclass
class Settings:
    schema_version: int = CURRENT_SCHEMA

    count_method: str = "chars" # Default to counting characters
    include_spaces: bool = True # Default to including spaces
    items_per_line: int = 63 # Default to 63 items per line (assuming characters)
    line_rate: float = 0.12 # Default to $0.12 per line
    line_rounding_scheme: str = "none" # Also standard (by .5), down (floor), up (ceil)
    # Add more settings as needed

    def update_from(self, other: "Settings") -> None:
        for f in fields(self):
            setattr(self, f.name, getattr(other, f.name))


def settings_path() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home()))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else: # Assume Linux or other Unix-like OS
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    folder = base / "LinePilot"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "settings.json"

def load_settings() -> Settings:
    path = settings_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return Settings() # Returns defaults if file does not exist or cannot be opened

    #TODO: Handle schema migrations here if needed in the future
    
    # keep only known keys, so old/extra keys never crash the app
    known = {f.name for f in fields(Settings)}
    return Settings(**{k: v for k, v in data.items() if k in known})

def save_settings(settings: Settings) -> None:
    path = settings_path()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
    tmp.replace(path) # atomic swap: prevents corruption if app crashes mid-write