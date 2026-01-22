#region generated meta
import typing
class Inputs(typing.TypedDict):
    input_path: str
    recursive: bool | None
class Outputs(typing.TypedDict):
    results: typing.NotRequired[typing.Any]
    summary: typing.NotRequired[str]
#endregion

import os
import chardet
from oocana import Context
from pathlib import Path


async def main(params: Inputs, context: Context) -> Outputs:
    """Detect encoding of text files."""

    input_path = params["input_path"]
    recursive = params.get("recursive", True)

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Path does not exist: {input_path}")

    # Collect files to process
    files_to_process = []

    if os.path.isfile(input_path):
        files_to_process.append(input_path)
    elif os.path.isdir(input_path):
        if recursive:
            # Recursively find all text files
            for root, dirs, files in os.walk(input_path):
                for file in files:
                    if file.lower().endswith(('.txt', '.log', '.csv', '.json', '.xml', '.md')):
                        files_to_process.append(os.path.join(root, file))
        else:
            # Only scan current directory
            for file in os.listdir(input_path):
                file_path = os.path.join(input_path, file)
                if os.path.isfile(file_path) and file.lower().endswith(('.txt', '.log', '.csv', '.json', '.xml', '.md')):
                    files_to_process.append(file_path)

    if not files_to_process:
        return {
            "results": [],
            "summary": "No text files found to process"
        }

    # Detect encoding for each file
    results = []
    total = len(files_to_process)

    for idx, file_path in enumerate(files_to_process):
        try:
            # Read file bytes for detection
            with open(file_path, 'rb') as f:
                raw_data = f.read()

            # Detect encoding
            detection = chardet.detect(raw_data)

            results.append({
                "file": file_path,
                "encoding": detection.get("encoding", "unknown"),
                "confidence": round(detection.get("confidence", 0) * 100, 2)
            })

            # Report progress
            if (idx + 1) % max(1, total // 10) == 0 or idx == total - 1:
                context.report_progress(int((idx + 1) / total * 100))

        except Exception as e:
            results.append({
                "file": file_path,
                "encoding": "error",
                "confidence": 0,
                "error": str(e)
            })

    context.report_progress(100)

    # Generate summary
    summary_lines = [f"Detected {len(results)} file(s):\n"]
    encoding_stats = {}

    for result in results:
        encoding = result["encoding"]
        encoding_stats[encoding] = encoding_stats.get(encoding, 0) + 1

        file_name = os.path.basename(result["file"])
        confidence = result.get("confidence", 0)
        summary_lines.append(f"  • {file_name}: {encoding} ({confidence}%)")

    summary_lines.append(f"\nEncoding distribution:")
    for encoding, count in sorted(encoding_stats.items(), key=lambda x: -x[1]):
        summary_lines.append(f"  • {encoding}: {count} file(s)")

    summary = "\n".join(summary_lines)

    # Preview results as table
    context.preview({
        "type": "table",
        "data": {
            "headers": ["File", "Encoding", "Confidence (%)"],
            "rows": [[os.path.basename(r["file"]), r["encoding"], r.get("confidence", 0)] for r in results]
        }
    })

    return {
        "results": results,
        "summary": summary
    }
