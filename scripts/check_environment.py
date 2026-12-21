"""Module: scripts/check_environment.py
Assigned owner: Lũy
Responsibility: Kiểm kê môi trường
Input: Python và PATH
Output: danh sách phiên bản
Development status: INIT03
AI assistance: Codex generated INIT01 and revised INIT03 under Lũy's direction.
"""

import platform
import re
import shutil
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

try:
    from packaging.requirements import InvalidRequirement, Requirement
except ImportError:
    Requirement = None


def check_line(line):
    line = re.sub(r"\s+#.*$", "", line).strip()
    if not line or line.startswith("#"):
        return None
    if Requirement is None:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", line):
            return line, "UNVERIFIED (requires packaging)"
        name, req = line, None
    else:
        try:
            req = Requirement(line)
        except InvalidRequirement:
            return line, "INVALID_REQUIREMENT"
        if req.marker and not req.marker.evaluate():
            return line, "NOT_APPLICABLE"
        name = req.name
    try:
        installed = version(name)
    except PackageNotFoundError:
        return line, "MISSING"
    if req and req.specifier and not req.specifier.contains(installed, prereleases=True):
        return line, f"VERSION_MISMATCH ({installed})"
    if req and (req.url or req.extras):
        return line, f"UNVERIFIED source/extras ({installed})"
    return line, f"PRESENT ({installed})"


def main():
    print(platform.platform(), platform.python_version(), sys.executable)
    print("Virtual environment:", sys.prefix if sys.prefix != sys.base_prefix else "inactive")
    ready = sys.version_info[:2] == (3, 11) and Requirement is not None
    if Requirement is None:
        print("packaging unavailable, constraints cannot be verified")
    requirements = Path(__file__).resolve().parents[1] / "requirements.txt"
    for line in requirements.read_text(encoding="utf-8-sig").splitlines():
        result = check_line(line)
        if result:
            print(*result)
            ready &= result[1].startswith(("PRESENT", "NOT_APPLICABLE"))
    engine = shutil.which("tesseract")
    print("Tesseract executable:", engine or "MISSING")
    print("Lab:", "PRESENT" if ready and engine else "INCOMPLETE")


if __name__ == "__main__":
    main()
