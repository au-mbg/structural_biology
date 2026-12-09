from pathlib import Path
import subprocess
import shutil
import re
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "course_notes"
EXPORTS = ROOT / "exports"

EXPORTS.mkdir(exist_ok=True)


# --------------------------------------------------
# Command-line arguments
# --------------------------------------------------

parser = argparse.ArgumentParser(
    description="Export structural biology teaching material."
)

parser.add_argument(
    "--te",
    nargs="+",
    type=int,
    help="Select TØ sessions, e.g. --te 1 4 10"
)

parser.add_argument(
    "--exam",
    nargs="+",
    help="Select exams, e.g. --exam 2025 2024-2"
)

parser.add_argument(
    "--format",
    choices=["docx", "pdf", "both"],
    default="both",
    help="Select output format"
)
parser.add_argument(
    "--version",
    choices=["student", "instructor"],
    default="instructor",
    help="Select student or instructor version"
)


parser.add_argument(
    "-student",
    action="store_const",
    const="student",
    dest="version",
    help="Export without answers"
)

parser.add_argument(
    "-pdf",
    action="store_const",
    const="pdf",
    dest="format",
    help="Export as PDF only"
)

parser.add_argument(
    "-word",
    action="store_const",
    const="docx",
    dest="format",
    help="Export as Word only"
)

parser.add_argument(
    "-material",
    action="store_true",
    help="Export supporting material instead of documents"
)

args = parser.parse_args()

if args.material:
    command = [
        sys.executable,
        str(Path(__file__).with_name("export_material.py"))
    ]

    if args.te:
        command.extend(["--te", *map(str, args.te)])

    if args.exam:
        command.extend(["--exam", *args.exam])

    subprocess.run(command, check=True)
    sys.exit(0)

suffix = (
    "instruktor"
    if args.version == "instructor"
    else "student"
)

# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def natural_sort(path):
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", path.name)
    ]


def get_numbers(file):
    return re.findall(r"\d+", file.stem)


def get_title(file):

    content = file.read_text(encoding="utf-8")

    metadata = re.match(
        r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)",
        content,
        flags=re.DOTALL
    )

    if metadata:
        title = re.search(
            r"^title:\s*(.+)$",
            metadata.group(1),
            flags=re.MULTILINE
        )

        if title:
            return title.group(1).strip().strip('"').strip("'")

    return file.stem.replace("_", " ")


def prepare_content(file):

    content = file.read_text(encoding="utf-8")

    # Remove download buttons from Word and PDF exports
    content = re.sub(
        r"\{\{<\s*download-button\b.*?>\}\}",
        "",
        content,
        flags=re.DOTALL
    )

    # Remove YAML metadata
    content = re.sub(
        r"\A---[ \t]*\r?\n.*?\r?\n---[ \t]*(?:\r?\n|$)",
        "",
        content,
        count=1,
        flags=re.DOTALL
    )

    lines = content.splitlines()
    headings = []
    fence = None

    # Identify headings outside code blocks
    for i, line in enumerate(lines):

        match = re.match(r"^\s*(`{3,}|~{3,})", line)

        if match:
            marker = match.group(1)

            if fence is None:
                fence = marker

            elif (
                marker[0] == fence[0]
                and len(marker) >= len(fence)
            ):
                fence = None

            continue

        if fence is None:

            heading = re.match(r"^(#{1,6})\s+", line)

            if heading:
                headings.append(
                    (i, len(heading.group(1)))
                )

    # Move internal headings below collection headings
    if any(level == 1 for _, level in headings):

        for i, level in headings:

            if level < 6:
                lines[i] = "#" + lines[i]

    return "\n".join(lines)


# --------------------------------------------------
# Select files
# --------------------------------------------------

def select_te(files, selected):

    if selected is None:
        return files

    result = [
        file for file in files
        if get_numbers(file)
        and int(get_numbers(file)[0]) in selected
    ]

    found = {
        int(get_numbers(file)[0])
        for file in result
    }

    missing = set(selected) - found

    if missing:
        raise ValueError(f"TØ sessions not found: {sorted(missing)}")

    return result


def select_exams(files, selected):

    if selected is None:
        return files

    result = []

    for selection in selected:

        matches = []

        for file in files:

            exam_id = "-".join(get_numbers(file))

            if (
                exam_id == selection
                or exam_id.startswith(selection + "-")
            ):
                matches.append(file)

        if not matches:
            raise ValueError(f"Exam not found: {selection}")

        result.extend(matches)

    return sorted(set(result), key=natural_sort)


# --------------------------------------------------
# Generate headings
# --------------------------------------------------

def make_heading(file, prefix):

    numbers = get_numbers(file)

    if prefix == "TØ":

        title = get_title(file)

        # Remove existing TØ number from title
        title = re.sub(
            r"^TØ\s*\d+\s*[-–—:.]*\s*",
            "",
            title,
            flags=re.IGNORECASE
        )

        return f"TØ {int(numbers[0]):02d} – {title}"

    if prefix == "Eksamen":

        return f"Eksamen {' – '.join(numbers)}"

    return get_title(file)


# --------------------------------------------------
# Export collection
# --------------------------------------------------


def export_collection(
    folder,
    files,
    title,
    output_name,
    prefix,
    version="instructor"
):

    subtitle = (
        "Instruktorversion"
        if version == "instructor"
        else "student"
    )

    show_solutions = (
        "true" if version == "instructor" else "false"
    )

    if not files:
        raise RuntimeError(f"No files found in {folder}")

    collection = folder / "_collection.qmd"

    if collection.exists():
        raise FileExistsError(
            f"Temporary file already exists: {collection}"
        )

    content = f"""---
title: "{title}"
subtitle: "{subtitle}"

teaching:
  show-solutions: {show_solutions}
  default-solution-title: "Svar"
  collapse-tips: true

filters:
  - ../_extensions/au-mbg/callout-solution/callout-solution.lua

format:
  docx:
    toc: true
    toc-depth: 1
    number-sections: false
  typst:
    toc: true
    toc-depth: 1
    number-sections: false
    margin:
      left: 2cm
      right: 2cm
      top: 2.5cm
      bottom: 2.5cm
---

"""

    print(f"\nExporting {title}")

    for i, file in enumerate(files):

        heading = make_heading(file, prefix)

        print(f"  {heading}")

        if i > 0:
            content += "{{< pagebreak >}}\n\n"

        content += f"# {heading}\n\n"
        content += prepare_content(file) + "\n\n"

    collection.write_text(content, encoding="utf-8")

    formats = []

    if args.format in ["docx", "both"]:
        formats.append(("docx", "docx"))

    if args.format in ["pdf", "both"]:
        formats.append(("typst", "pdf"))

    try:

        for format_name, extension in formats:

            subprocess.run(
                [
                    "quarto",
                    "render",
                    collection.name,
                    "--to",
                    format_name
                ],
                cwd=folder,
                check=True
            )

            output = collection.with_suffix(
                f".{extension}"
            )

            destination = (
                EXPORTS / f"{output_name}.{extension}"
            )

            shutil.move(output, destination)

            print(f"Saved: {destination}")

    finally:

        collection.unlink(missing_ok=True)



# --------------------------------------------------
# Find teaching material
# --------------------------------------------------

te_folder = COURSE / "exercises"
exam_folder = COURSE / "exam_sets"

te_files = sorted(
    te_folder.glob("te_*.qmd"),
    key=natural_sort
)

exam_files = sorted(
    exam_folder.glob("exam_*.qmd"),
    key=natural_sort
)


# --------------------------------------------------
# Export TØ sessions
# --------------------------------------------------

if args.te is not None or args.exam is None:

    selected_files = select_te(te_files, args.te)

    output_name = f"TOE-{suffix}"

    if args.te is not None:

        numbers = "-".join(
            str(n) for n in sorted(set(args.te))
        )

        output_name += f"-{numbers}"

    export_collection(
        folder=te_folder,
        files=selected_files,
        title="Strukturbiologi – TØ-opgaver",
        output_name=output_name,
        prefix="TØ",
        version=args.version
    )


# --------------------------------------------------
# Export exams
# --------------------------------------------------

if args.exam is not None or args.te is None:

    selected_files = select_exams(
        exam_files,
        args.exam
    )

    output_name = f"Eksamen-{suffix}"

    if args.exam is not None:
        output_name += "-" + "_".join(args.exam)

    export_collection(
        folder=exam_folder,
        files=selected_files,
        title="Strukturbiologi – Eksamensopgaver",
        output_name=output_name,
        prefix="Eksamen",
        version=args.version
    )


print("\nExport completed.")
