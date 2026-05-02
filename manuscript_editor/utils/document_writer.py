"""Write pipeline outputs (edited text, analysis reports) to the outputs directory."""

import pathlib
import datetime


def _outputs_dir(base_dir: str | pathlib.Path | None = None) -> pathlib.Path:
    if base_dir is None:
        base_dir = pathlib.Path(__file__).resolve().parents[2] / "outputs"
    out = pathlib.Path(base_dir)
    out.mkdir(parents=True, exist_ok=True)
    return out


def save_text(
    content: str,
    filename: str,
    base_dir: str | pathlib.Path | None = None,
) -> pathlib.Path:
    """Write *content* to outputs/<filename> and return the path."""
    dest = _outputs_dir(base_dir) / filename
    dest.write_text(content, encoding="utf-8")
    return dest


def save_report(
    report_text: str,
    base_dir: str | pathlib.Path | None = None,
) -> pathlib.Path:
    """Write the final editorial report with a timestamped filename."""
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    return save_text(report_text, f"editorial_report_{ts}.txt", base_dir)
