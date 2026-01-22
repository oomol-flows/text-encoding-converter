# Text Encoding Converter

Text file encoding detection and conversion toolkit with auto-detection and batch processing support.

## Features

- **Detect Text Encoding**: Automatically detect the encoding format of text files (UTF-8, GBK, GB2312, etc.)
- **Convert Text Encoding**: Convert text file encoding format with auto-detection and batch processing support
- **Batch Processing**: Process multiple files recursively in folders
- **Progress Tracking**: Real-time progress reporting for long-running operations
- **Visual Preview**: Table-based results preview with detailed statistics

## Blocks

### detect-encoding
Automatically detect the encoding format of text files.

**Inputs:**
- `input_path`: File or folder path to detect encoding
- `recursive`: Recursively scan folders for text files (default: true)

**Outputs:**
- `results`: Detection results (list of {file, encoding, confidence})
- `summary`: Summary text of detection results

### convert-encoding
Convert text file encoding format with auto-detection and batch processing support.

**Inputs:**
- `input_path`: File or folder path to convert
- `source_encoding`: Source encoding (leave empty for auto-detection)
- `target_encoding`: Target encoding format
- `recursive`: Recursively scan folders (default: true)
- `error_handling`: Error handling strategy (replace/strict/ignore)
- `output_dir`: Output directory (leave empty to overwrite original files)
- `suffix`: Suffix for converted files (e.g., '_utf8')

**Outputs:**
- `output_paths`: List of converted file paths
- `summary`: Conversion summary report
- `total_files`: Total number of files processed
- `success_count`: Number of successfully converted files
- `error_count`: Number of failed conversions

## Supported Encodings

- UTF-8
- GBK, GB2312, GB18030
- BIG5
- Shift-JIS, EUC-JP
- EUC-KR
- ISO-8859-1, Windows-1252

## Dependencies

- Python >=3.11
- chardet >=5.2.0