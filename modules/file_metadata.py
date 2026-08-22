import json
import os
from datetime import datetime

import exifread
from PIL import Image


def get_file_information(file_path):

    stat = os.stat(file_path)

    return {
        "filename": os.path.basename(file_path),
        "extension": os.path.splitext(file_path)[1].lower(),
        "size_bytes": stat.st_size,
        "created": datetime.fromtimestamp(
            stat.st_ctime
        ).isoformat(),
        "modified": datetime.fromtimestamp(
            stat.st_mtime
        ).isoformat(),
        "accessed": datetime.fromtimestamp(
            stat.st_atime
        ).isoformat()
    }


def extract_image_metadata(file_path):

    metadata = {}

    try:

        with open(
            file_path,
            "rb"
        ) as file:

            tags = exifread.process_file(
                file,
                details=False
            )

        for tag, value in tags.items():

            metadata[str(tag)] = str(value)

    except Exception as error:

        metadata["error"] = str(error)

    return metadata


def extract_basic_image_info(file_path):

    result = {}

    try:

        with Image.open(
            file_path
        ) as image:

            result["format"] = image.format
            result["mode"] = image.mode
            result["width"] = image.width
            result["height"] = image.height

            if image.info:

                result["embedded_info"] = {
                    str(key): str(value)
                    for key, value
                    in image.info.items()
                    if isinstance(
                        value,
                        (str, int, float, bytes)
                    )
                }

    except Exception:
        pass

    return result


def analyze_file(file_path):

    result = {
        "file": get_file_information(
            file_path
        ),
        "image": {},
        "metadata": {}
    }

    result["image"] = extract_basic_image_info(
        file_path
    )

    extension = result["file"]["extension"]

    image_extensions = {
        ".jpg",
        ".jpeg",
        ".tif",
        ".tiff",
        ".png",
        ".webp"
    }

    if extension in image_extensions:

        result["metadata"] = extract_image_metadata(
            file_path
        )

    return result


def display_results(result):

    print("\n" + "=" * 70)
    print("                  FILE METADATA ANALYSIS")
    print("=" * 70)

    file_info = result["file"]

    print("\n[ FILE INFORMATION ]")

    print(
        f"  Filename  : "
        f"{file_info['filename']}"
    )

    print(
        f"  Extension : "
        f"{file_info['extension'] or 'None'}"
    )

    print(
        f"  Size      : "
        f"{file_info['size_bytes']} bytes"
    )

    print(
        f"  Created   : "
        f"{file_info['created']}"
    )

    print(
        f"  Modified  : "
        f"{file_info['modified']}"
    )

    print(
        f"  Accessed  : "
        f"{file_info['accessed']}"
    )

    image_info = result["image"]

    if image_info:

        print("\n[ IMAGE INFORMATION ]")

        print(
            f"  Format : "
            f"{image_info.get('format', 'N/A')}"
        )

        print(
            f"  Mode   : "
            f"{image_info.get('mode', 'N/A')}"
        )

        print(
            f"  Width  : "
            f"{image_info.get('width', 'N/A')}"
        )

        print(
            f"  Height : "
            f"{image_info.get('height', 'N/A')}"
        )

    metadata = result["metadata"]

    print("\n[ METADATA ]")

    if not metadata:

        print(
            "  No readable EXIF metadata found."
        )

    elif "error" in metadata:

        print(
            f"  Error: {metadata['error']}"
        )

    else:

        for key, value in metadata.items():

            print(
                f"  {key}: {value}"
            )


def save_report(result):

    os.makedirs(
        "reports",
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = (
        f"reports/metadata_"
        f"{timestamp}.json"
    )

    report = {
        "tool": "Shield OSINT",
        "module": "File Metadata Analysis",
        "timestamp": datetime.now().isoformat(),
        "results": result
    }

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    return filename


def run_file_metadata():

    print("\n" + "=" * 70)
    print("                  SHIELD OSINT")
    print("                 FILE METADATA")
    print("=" * 70)

    file_path = input(
        "\nEnter file path: "
    ).strip().strip('"')

    if not file_path:

        print(
            "\n[!] File path cannot be empty."
        )

        return

    if not os.path.isfile(file_path):

        print(
            "\n[!] File does not exist."
        )

        return

    print(
        "\n[+] Reading file information..."
    )

    print(
        "[+] Extracting available metadata..."
    )

    try:

        result = analyze_file(
            file_path
        )

        display_results(
            result
        )

        report = save_report(
            result
        )

        print(
            "\n" + "-" * 70
        )

        print(
            f"[+] Report saved: {report}"
        )

        print(
            "-" * 70
        )

    except KeyboardInterrupt:

        print(
            "\n\n[!] Operation cancelled."
        )

    except Exception as error:

        print(
            f"\n[!] Metadata analysis error: {error}"
        )