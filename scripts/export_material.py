"""Archive local supporting files for TØ lessons and exam sets, excluding images."""

import argparse
import mimetypes
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile

if __package__:
    from .helpers import QMDDocument
else:
    from helpers import QMDDocument

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT / "course_notes"

MARKDOWN_LINK = re.compile(r'\]\(\s*(?:<([^>\n]+)>|([^\s)]+))')
INCLUDE = re.compile(r'\{\{<\s*include\s+(?:"([^"]+)"|([^\s>]+))\s*>\}\}')
PYMOL_SCRIPT = re.compile(r'^\s*(?:run\s+|@)\s*(?:"([^"]+)"|([^\s,]+))', re.MULTILINE)


def select_documents(te, exams):
    documents = []
    if te is not None or exams is None:
        lessons = sorted((COURSE / "exercises").glob("te_*.qmd"))
        by_session = {path: int(path.stem.split("_")[1]) for path in lessons}
        if te is not None:
            missing = set(te) - set(by_session.values())
            if missing:
                raise ValueError(f"TØ sessions not found: {sorted(missing)}")
            lessons = [path for path in lessons if by_session[path] in te]
        documents.extend(lessons)

    if exams is not None or te is None:
        exam_sets = sorted((COURSE / "exam_sets").glob("exam_*.qmd"))
        by_id = {
            path: path.stem.removeprefix("exam_").replace("_", "-")
            for path in exam_sets
        }
        if exams is not None:
            selected = set()
            for exam in exams:
                matches = {
                    path for path, exam_id in by_id.items()
                    if exam_id == exam or exam_id.startswith(f"{exam}-")
                }
                if not matches:
                    raise ValueError(f"Exam not found: {exam}")
                selected.update(matches)
            exam_sets = sorted(selected)
        documents.extend(exam_sets)

    return documents


def local_path(document, target):
    url = urlsplit(target)
    if url.scheme or url.netloc or not url.path:
        return None
    path = unquote(url.path)
    if path.startswith("/"):
        return (COURSE / path.lstrip("/")).resolve()
    return (document.parent / path).resolve()


def collect_material(documents):
    material = set()
    missing = set()

    for path in documents:
        document = QMDDocument(path)
        references = set(document.find_downloads())
        for pattern in (MARKDOWN_LINK, INCLUDE):
            for quoted, plain in pattern.findall(document.content):
                reference = local_path(path, quoted or plain)
                if reference is not None and reference.suffix.lower() not in {
                    "", ".qmd", ".md", ".html"
                }:
                    references.add(reference)

        while references:
            reference = references.pop()
            if reference in material:
                continue
            if not reference.is_relative_to(COURSE):
                raise ValueError(f"{path.name} references a file outside course_notes: {reference}")
            relative_path = reference.relative_to(COURSE)
            media_type, _ = mimetypes.guess_type(reference.name)
            if "figures" in relative_path.parts[:-1] or (
                media_type and media_type.startswith("image/")
            ):
                continue
            if reference.is_file():
                material.add(reference)
                if reference.suffix.lower() == ".pml":
                    for quoted, plain in PYMOL_SCRIPT.findall(reference.read_text(encoding="utf-8")):
                        dependency = local_path(reference, quoted or plain)
                        if dependency is not None:
                            references.add(dependency)
            else:
                missing.add((path.name, relative_path))

    return material, sorted(missing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--te", nargs="+", type=int, help="Select TØ sessions, e.g. --te 1 4 10")
    parser.add_argument("--exam", nargs="+", help="Select exam sets, e.g. --exam 2025 2024-2")
    parser.add_argument("--output", type=Path, help="Destination ZIP file")
    args = parser.parse_args()

    try:
        documents = select_documents(args.te, args.exam)
        material = {}
        missing = []
        for document in documents:
            if document.parent.name == "exercises":
                session = int(document.stem.split("_")[1])
                folder = Path("TE") / f"TE {session}"
            else:
                exam_id = document.stem.removeprefix("exam_").replace("_", "-")
                folder = Path("exams") / f"Exam {exam_id}"

            files, missing_files = collect_material([document])
            missing.extend(missing_files)
            for path in sorted(files):
                archive_path = folder / path.name
                if archive_path in material and material[archive_path] != path:
                    raise ValueError(f"Multiple files would be saved as {archive_path}")
                material[archive_path] = path
    except ValueError as error:
        parser.error(str(error))

    if missing:
        parser.exit(1, "Missing referenced files:\n" + "".join(
            f"  {document}: {reference}\n" for document, reference in missing
        ))
    if not material:
        parser.exit(1, "No supporting files found for the selected documents.\n")

    name = "material"
    if args.te:
        name += "-te-" + "-".join(map(str, sorted(set(args.te))))
    if args.exam:
        name += "-exam-" + "_".join(sorted(set(args.exam)))
    output = args.output or ROOT / "exports" / f"{name}.zip"

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp_dir:
        archive = Path(temp_dir) / "material.zip"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
            for archive_path, path in sorted(material.items()):
                bundle.write(path, archive_path.as_posix())
        archive.replace(output)

    print(f"Saved {len(material)} files to {output}")


if __name__ == "__main__":
    main()
