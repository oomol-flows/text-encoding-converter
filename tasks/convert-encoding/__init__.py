#region generated meta
import typing
class Inputs(typing.TypedDict):
    input_path: str
    source_encoding: str | None
    target_encoding: typing.Literal["UTF-8", "GBK", "GB2312", "GB18030", "BIG5", "Shift-JIS", "EUC-JP", "EUC-KR", "ISO-8859-1", "Windows-1252"]
    recursive: bool | None
    error_handling: typing.Literal["replace", "strict", "ignore"] | None
    output_dir: str | None
    suffix: str | None
class Outputs(typing.TypedDict):
    output_paths: typing.NotRequired[list[str]]
    summary: typing.NotRequired[str]
    total_files: typing.NotRequired[float]
    success_count: typing.NotRequired[float]
    error_count: typing.NotRequired[float]
#endregion

import os
import shutil
import chardet
from oocana import Context
from pathlib import Path


async def main(params: Inputs, context: Context) -> Outputs:
    """Convert text file encoding with auto-detection and batch processing."""

    input_path = params["input_path"]
    source_encoding = params.get("source_encoding") or None
    if source_encoding:
        source_encoding = source_encoding.strip() or None
    target_encoding = params["target_encoding"]
    recursive = params.get("recursive", True)
    error_handling = params.get("error_handling", "replace")
    output_dir = params.get("output_dir") or None
    if output_dir:
        output_dir = output_dir.strip() or None
    suffix = params.get("suffix") or ""
    if suffix:
        suffix = suffix.strip()

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Path does not exist: {input_path}")

    # Collect files to process
    files_to_process = []

    if os.path.isfile(input_path):
        files_to_process.append(input_path)
    elif os.path.isdir(input_path):
        if recursive:
            for root, dirs, files in os.walk(input_path):
                for file in files:
                    if file.lower().endswith(('.txt', '.log', '.csv', '.json', '.xml', '.md')):
                        files_to_process.append(os.path.join(root, file))
        else:
            for file in os.listdir(input_path):
                file_path = os.path.join(input_path, file)
                if os.path.isfile(file_path) and file.lower().endswith(('.txt', '.log', '.csv', '.json', '.xml', '.md')):
                    files_to_process.append(file_path)

    if not files_to_process:
        raise ValueError("No text files found to process")

    # Process each file
    output_paths = []
    success_count = 0
    error_count = 0
    conversion_details = []
    total = len(files_to_process)

    # Prepare output directory if specified
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    for idx, file_path in enumerate(files_to_process):
        try:
            # Detect source encoding if not specified
            detected_encoding = source_encoding
            if not detected_encoding:
                with open(file_path, 'rb') as f:
                    raw_data = f.read()
                detection = chardet.detect(raw_data)
                detected_encoding = detection.get("encoding")

                if not detected_encoding:
                    raise ValueError(f"Unable to detect encoding for {file_path}")

            # Read file with detected/specified encoding
            with open(file_path, 'r', encoding=detected_encoding, errors=error_handling) as f:
                content = f.read()

            # Determine output path
            if output_dir:
                # Save to output directory, preserving relative structure
                if os.path.isdir(input_path):
                    rel_path = os.path.relpath(file_path, input_path)
                    output_path = os.path.join(output_dir, rel_path)
                else:
                    output_path = os.path.join(output_dir, os.path.basename(file_path))

                # Create subdirectories if needed
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
            else:
                output_path = file_path

            # Add suffix if specified
            if suffix:
                name, ext = os.path.splitext(output_path)
                output_path = f"{name}{suffix}{ext}"

            # Write file with target encoding
            with open(output_path, 'w', encoding=target_encoding, errors=error_handling) as f:
                f.write(content)

            output_paths.append(output_path)
            success_count += 1

            conversion_details.append({
                "file": os.path.basename(file_path),
                "from": detected_encoding,
                "to": target_encoding,
                "status": "success",
                "output": output_path
            })

        except Exception as e:
            error_count += 1
            conversion_details.append({
                "file": os.path.basename(file_path),
                "status": "error",
                "error": str(e)
            })

        # Report progress
        if (idx + 1) % max(1, total // 10) == 0 or idx == total - 1:
            context.report_progress(int((idx + 1) / total * 100))

    context.report_progress(100)

    # Generate summary
    summary_lines = [
        f"Conversion Summary:",
        f"  Total files: {total}",
        f"  Successful: {success_count}",
        f"  Failed: {error_count}",
        f"\nDetails:"
    ]

    for detail in conversion_details:
        if detail["status"] == "success":
            summary_lines.append(
                f"  ✓ {detail['file']}: {detail['from']} → {detail['to']}"
            )
        else:
            summary_lines.append(
                f"  ✗ {detail['file']}: {detail['error']}"
            )

    summary = "\n".join(summary_lines)

    # Preview results as table
    table_rows = []
    for detail in conversion_details:
        if detail["status"] == "success":
            table_rows.append([
                detail["file"],
                detail["from"],
                detail["to"],
                "✓"
            ])
        else:
            table_rows.append([
                detail["file"],
                "-",
                "-",
                f"✗ {detail.get('error', 'Unknown error')[:30]}"
            ])

    context.preview({
        "type": "table",
        "data": {
            "headers": ["File", "Source Encoding", "Target Encoding", "Status"],
            "rows": table_rows
        }
    })

    return {
        "output_paths": output_paths,
        "summary": summary,
        "total_files": total,
        "success_count": success_count,
        "error_count": error_count
    }
