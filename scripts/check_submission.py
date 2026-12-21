"""Module: scripts/check_submission.py
Assigned owner: Lũy
Responsibility: Kiểm kê hồ sơ
Input: thư mục dự án
Output: trạng thái, không chấm nội dung
Development status: INIT03
AI assistance: Codex generated INIT01 and revised INIT03 under Lũy's direction.
"""

import argparse
import ast
import csv
import json
import re
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = """
.gitignore
README.md
README.txt
config/captcha.json
config/cnn.json
config/ocr.json
config/survey.json
data/README.md
docs/AI_USAGE.md
docs/ARCHITECTURE.md
docs/ASSIGNMENT.md
docs/CONTRIBUTION_CONFIRMATION.md
docs/DATA_CONTRACT.md
docs/DEMO_SCRIPT.md
docs/GIT_WORKFLOW.md
docs/PEER_REVIEW_TEMPLATE.md
docs/PROJECT_PLAN.md
docs/SUBMISSION_CHECKLIST.md
docs/SURVEY_PROTOCOL.md
docs/TEST_PLAN.md
docs/management/CHANGELOG.md
docs/management/INTEGRATION_PLAN.md
docs/management/REVIEW_LOG.md
docs/management/TASK_TRACKER.md
docs/presentation/SLIDE_OUTLINE.md
docs/report/00_cover.md
docs/report/01_introduction.md
docs/report/02_theory_threat_model.md
docs/report/03_design.md
docs/report/04_ocr.md
docs/report/05_cnn.md
docs/report/06_testing_results.md
docs/report/07_evaluation.md
docs/report/08_contribution.md
docs/report/09_references.md
docs/tasks/Luy.md
docs/tasks/Quan.md
docs/tasks/Tram.md
docs/tasks/Trung.md
docs/worklogs/Luy.md
docs/worklogs/Quan.md
docs/worklogs/Tram.md
docs/worklogs/Trung.md
evidence/README.md
main.py
requirements.txt
scripts/check_environment.py
scripts/check_submission.py
src/__init__.py
src/cnn/__init__.py
src/cnn/dataset.py
src/cnn/evaluator.py
src/cnn/model.py
src/cnn/train.py
src/common/__init__.py
src/common/contracts.py
src/common/utils.py
src/evaluation/__init__.py
src/evaluation/charts.py
src/evaluation/comparison.py
src/evaluation/metrics.py
src/generator/__init__.py
src/generator/captcha_generator.py
src/generator/dataset_builder.py
src/generator/noise.py
src/ocr/__init__.py
src/ocr/evaluator.py
src/ocr/recognizer.py
src/survey/__init__.py
src/survey/storage.py
src/survey/survey_manager.py
src/ui/__init__.py
src/ui/app.py
src/ui/pages/__init__.py
tests/test_cnn.py
tests/test_generator.py
tests/test_integration.py
tests/test_metrics.py
tests/test_ocr.py
tests/test_survey.py
""".split()
FOLDERS = """data/captchas data/survey models evidence/generator evidence/ocr
evidence/cnn evidence/comparison evidence/tests evidence/screenshots""".split()
SUMMARY = ("method level expected valid correct wrong blank missing technical_errors "
           "excluded accuracy_pct error_pct mean_ms median_ms")
OUTPUTS = {
    "data/captchas/manifest.csv": "sample_id source_id level image_path label split",
    "data/captchas/common.csv": "sample_id",
    "evidence/ocr/results.csv": "run_id sample_id level method prediction status correct duration_ms",
    "evidence/cnn/results.csv": "run_id sample_id level method prediction status correct duration_ms",
    "evidence/comparison/full_test.csv": SUMMARY,
    "evidence/comparison/common.csv": SUMMARY,
}
REVIEW = "READY_FOR_MANUAL_REVIEW"


def inspect(path, final):
    if not path.is_file():
        return "MISSING"
    if not path.stat().st_size:
        return "INCOMPLETE"
    try:
        text = path.read_text(encoding="utf-8-sig").strip()
        if not text:
            return "INCOMPLETE"
        if path.suffix == ".py":
            tree = ast.parse(text)
            if final and path.name != "__init__.py":
                doc = ast.get_docstring(tree) or ""
                if "Development status: NOT_IMPLEMENTED" in doc:
                    return "INCOMPLETE"
                if any(isinstance(n, ast.Raise) and n.exc and
                       ast.unparse(n.exc).startswith("NotImplementedError") for n in ast.walk(tree)):
                    return "INCOMPLETE"
                if path.name.startswith("test_"):
                    tests = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                             and n.name.startswith("test_")]
                    if not tests or any("pytest.mark.skip" in ast.unparse(d)
                                        for n in tests for d in n.decorator_list):
                        return "INCOMPLETE"
                if path.name == "main.py" and "INIT01" in text and "NOT_IMPLEMENTED" in text:
                    return "INCOMPLETE"
        elif path.suffix == ".json":
            config = json.loads(text)
            if not isinstance(config, dict) or not config or (
                    final and config.get("status") == "NOT_IMPLEMENTED"):
                return "INCOMPLETE"
        elif final:
            if path.name == "AI_USAGE.md" and not any(
                    line.strip() and not line.startswith(("#", "|")) for line in text.splitlines()):
                return "INCOMPLETE"
            if path.name == "README.txt" and not re.search(r"^Khai báo AI:[ \t]*\S", text, re.M):
                return "INCOMPLETE"
            if path.parent.name == "report" and re.search(r"^Phụ trách .*NOT_IMPLEMENTED", text, re.M):
                return "INCOMPLETE"
            if path.parent.name == "worklogs" and len(re.findall(
                    r"^- Công việc .*—[ \t]*\S", text, re.M)) < 3:
                return "INCOMPLETE"
            if path.name == "CONTRIBUTION_CONFIRMATION.md" and "CHƯA CẬP NHẬT" in text:
                return "INCOMPLETE"
            if path.name == "README.txt" and any("CHƯA CẬP NHẬT" in line
                    for line in text.splitlines() if not line.startswith("Video demo:")):
                return "INCOMPLETE"
    except (SyntaxError, UnicodeError, ValueError):
        return "INCOMPLETE"
    return "PRESENT"


def product(path):
    if not path.is_file():
        return "MISSING"
    try:
        if path.suffix == ".pptx":
            with ZipFile(path) as deck:
                valid = "ppt/presentation.xml" in deck.namelist() and any(
                    name.startswith("ppt/slides/slide") for name in deck.namelist())
        else:
            with path.open("rb") as stream:
                head = stream.read(16)
            valid = head.startswith(b"%PDF-") if path.suffix == ".pdf" else head[4:8] == b"ftyp"
        return REVIEW if valid and path.stat().st_size > 16 else "INCOMPLETE"
    except BadZipFile:
        return "INCOMPLETE"


def data_file(path, fields):
    if not path.is_file():
        return "MISSING"
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream)
            if set(fields.split()).issubset(rows.fieldnames or []) and any(
                    all((row.get(k) or "").strip() for k in fields.split()
                        if k not in {"prediction", "duration_ms", "correct"}) for row in rows):
                return REVIEW
    except (UnicodeError, csv.Error):
        pass
    return "INCOMPLETE"


def check(root, final):
    states = {p: inspect(root / p, final) for p in REQUIRED}
    for folder in FOLDERS:
        states[folder] = "PRESENT" if (root / folder).is_dir() else "MISSING"
    if not final:
        states["Final deliverables"] = "NOT_APPLICABLE"
        return states
    for p, fields in OUTPUTS.items():
        states[p] = data_file(root / p, fields)
    for folder in FOLDERS:
        if folder in ("models", "data/survey", "evidence/screenshots"):
            continue
        suffixes = {".png"} if folder == "data/captchas" else {
            ".log", ".txt", ".csv", ".png", ".jpg", ".json", ".pdf", ".html"}
        if (root / folder).is_dir():
            states[folder] = REVIEW if any(
                p.is_file() and p.suffix.lower() in suffixes and p.stat().st_size
                for p in (root / folder).rglob("*")) else "INCOMPLETE"
    states["BaoCao.pdf"] = product(root / "BaoCao.pdf")
    slides = [product(root / ("Slide." + ext)) for ext in ("pdf", "pptx")]
    states["Slide"] = next(s for s in (REVIEW, "INCOMPLETE", "MISSING") if s in slides)
    states["Video"] = product(root / "video_demo.mp4")
    if states["README.txt"] != "MISSING":
        text = (root / "README.txt").read_text(encoding="utf-8-sig", errors="replace")
        if re.search(r"^Video demo: https?://\S+", text, re.M):
            states["Video"] = REVIEW
    return states


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("scaffold", "final"), default="scaffold")
    mode = parser.parse_args().mode
    states = check(ROOT, mode == "final")
    for path, status in states.items():
        if status != "PRESENT":
            print(path, status)
    missing = sum(s in {"MISSING", "INCOMPLETE"} for s in states.values())
    print(mode, "PRESENT", list(states.values()).count("PRESENT"), "issues", missing)
    print("Checklist:", "INCOMPLETE" if missing else REVIEW)


if __name__ == "__main__":
    main()
