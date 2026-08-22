import hashlib
import json
import os
from datetime import datetime

from PIL import Image, ExifTags

try:
    from config import SERPAPI_KEY
except ImportError:
    SERPAPI_KEY = ""

try:
    import requests
except ImportError:
    requests = None


IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
    ".gif",
    ".tiff",
    ".tif"
}


def calculate_hashes(file_path):

    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        while True:

            chunk = file.read(1024 * 1024)

            if not chunk:
                break

            md5.update(chunk)
            sha1.update(chunk)
            sha256.update(chunk)

    return {
        "md5": md5.hexdigest(),
        "sha1": sha1.hexdigest(),
        "sha256": sha256.hexdigest()
    }


def extract_exif(file_path):

    metadata = {}

    try:

        with Image.open(file_path) as image:

            exif = image.getexif()

            if not exif:
                return metadata

            for tag_id, value in exif.items():

                tag_name = ExifTags.TAGS.get(
                    tag_id,
                    str(tag_id)
                )

                try:
                    metadata[tag_name] = str(value)
                except Exception:
                    metadata[tag_name] = repr(value)

    except Exception as error:

        metadata["error"] = str(error)

    return metadata


def get_basic_image_information(file_path):

    information = {}

    try:

        with Image.open(file_path) as image:

            information["format"] = image.format
            information["mode"] = image.mode
            information["width"] = image.width
            information["height"] = image.height

            information["animated"] = getattr(
                image,
                "is_animated",
                False
            )

            information["frames"] = getattr(
                image,
                "n_frames",
                1
            )

            information["dpi"] = image.info.get(
                "dpi"
            )

    except Exception as error:

        information["error"] = str(error)

    return information


def perform_reverse_image_search(file_path):

    """
    Performs reverse-image search only when a valid
    SerpAPI configuration is available.

    The local image itself is never uploaded unless
    the configured search provider requires it.
    """

    if not SERPAPI_KEY:

        return {
            "available": False,
            "reason": (
                "SERPAPI_KEY is not configured."
            ),
            "results": []
        }

    if requests is None:

        return {
            "available": False,
            "reason": (
                "The requests package is not installed."
            ),
            "results": []
        }

    # SerpAPI's exact reverse-image workflow can
    # change depending on the selected engine/API.
    #
    # We intentionally don't pretend that a local
    # image can automatically be searched everywhere.
    #
    # This function currently reports the integration
    # status and is ready for a provider-specific
    # implementation.

    return {
        "available": False,
        "reason": (
            "Reverse-image provider integration "
            "is not enabled yet."
        ),
        "results": []
    }


def analyze_image(file_path):

    if not os.path.isfile(file_path):

        raise FileNotFoundError(
            "Image file does not exist."
        )

    extension = os.path.splitext(
        file_path
    )[1].lower()

    if extension not in IMAGE_EXTENSIONS:

        raise ValueError(
            "Unsupported image format."
        )

    stat = os.stat(file_path)

    result = {

        "file": {
            "filename": os.path.basename(
                file_path
            ),
            "path": os.path.abspath(
                file_path
            ),
            "extension": extension,
            "size_bytes": stat.st_size,
            "created": datetime.fromtimestamp(
                stat.st_ctime
            ).isoformat(),
            "modified": datetime.fromtimestamp(
                stat.st_mtime
            ).isoformat()
        },

        "hashes": calculate_hashes(
            file_path
        ),

        "image": get_basic_image_information(
            file_path
        ),

        "exif": extract_exif(
            file_path
        ),

        "reverse_image_search":
            perform_reverse_image_search(
                file_path
            )
    }

    return result


def display_results(result):

    print("\n" + "=" * 70)
    print("                    IMAGE INTELLIGENCE")
    print("=" * 70)

    file_info = result["file"]

    print("\n[ FILE INFORMATION ]")

    print(
        f"  Filename : "
        f"{file_info['filename']}"
    )

    print(
        f"  Size     : "
        f"{file_info['size_bytes']} bytes"
    )

    print(
        f"  Format   : "
        f"{file_info['extension']}"
    )

    print("\n[ IMAGE INFORMATION ]")

    image_info = result["image"]

    if "error" in image_info:

        print(
            f"  Error: {image_info['error']}"
        )

    else:

        print(
            f"  Format    : "
            f"{image_info.get('format', 'N/A')}"
        )

        print(
            f"  Dimensions: "
            f"{image_info.get('width', 'N/A')} x "
            f"{image_info.get('height', 'N/A')}"
        )

        print(
            f"  Mode      : "
            f"{image_info.get('mode', 'N/A')}"
        )

        print(
            f"  Animated  : "
            f"{image_info.get('animated', False)}"
        )

        print(
            f"  Frames    : "
            f"{image_info.get('frames', 1)}"
        )

        if image_info.get("dpi"):

            print(
                f"  DPI       : "
                f"{image_info['dpi']}"
            )

    print("\n[ FILE HASHES ]")

    hashes = result["hashes"]

    print(
        f"  MD5    : {hashes['md5']}"
    )

    print(
        f"  SHA1   : {hashes['sha1']}"
    )

    print(
        f"  SHA256 : {hashes['sha256']}"
    )

    print("\n[ EXIF / METADATA ]")

    exif = result["exif"]

    if not exif:

        print(
            "  No EXIF metadata found."
        )

    elif "error" in exif:

        print(
            f"  Error: {exif['error']}"
        )

    else:

        for key, value in exif.items():

            print(
                f"  {key}: {value}"
            )

    print("\n[ REVERSE IMAGE SEARCH ]")

    reverse = result[
        "reverse_image_search"
    ]

    if reverse["available"]:

        print(
            "  [+] Reverse image search available."
        )

        if reverse["results"]:

            for index, item in enumerate(
                reverse["results"],
                start=1
            ):

                print(
                    f"  [{index}] "
                    f"{item}"
                )

        else:

            print(
                "  No matching results returned."
            )

    else:

        print(
            "  [-] Not available."
        )

        print(
            f"  Reason: {reverse['reason']}"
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
        f"reports/image_"
        f"{timestamp}.json"
    )

    report = {

        "tool": "Shield OSINT",

        "module": (
            "Image Intelligence"
        ),

        "timestamp":
            datetime.now().isoformat(),

        "results":
            result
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


def run_image_intelligence():

    print("\n" + "=" * 70)
    print("                    SHIELD OSINT")
    print("                   IMAGE INTELLIGENCE")
    print("=" * 70)

    file_path = input(
        "\nEnter image path: "
    ).strip().strip('"')

    if not file_path:

        print(
            "\n[!] Image path cannot be empty."
        )

        return

    if not os.path.isfile(file_path):

        print(
            "\n[!] Image file does not exist."
        )

        return

    print(
        "\n[+] Reading image..."
    )

    print(
        "[+] Calculating file hashes..."
    )

    print(
        "[+] Extracting image information..."
    )

    print(
        "[+] Extracting EXIF metadata..."
    )

    if SERPAPI_KEY:

        print(
            "[+] Reverse-image search API configured."
        )

    else:

        print(
            "[!] Reverse-image search API not configured."
        )

        print(
            "[+] Continuing with local analysis..."
        )

    try:

        result = analyze_image(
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
            f"\n[!] Image Intelligence error: {error}"
        )