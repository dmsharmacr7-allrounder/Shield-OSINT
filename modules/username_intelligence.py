import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

import requests


USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/151.0 Safari/537.36"
)


# ============================================================
# SUPPORTED PLATFORMS
# ============================================================

PLATFORMS = [
    {
        "name": "Instagram",
        "url": "https://www.instagram.com/{username}/"
    },
    {
        "name": "Steam",
        "url": "https://steamcommunity.com/id/{username}"
    },
    {
        "name": "LinkedIn",
        "url": "https://www.linkedin.com/in/{username}"
    },
    {
        "name": "Facebook",
        "url": "https://www.facebook.com/{username}"
    },
    {
        "name": "GitHub",
        "url": "https://github.com/{username}"
    },
    {
        "name": "Reddit",
        "url": "https://www.reddit.com/user/{username}/"
    },
    {
        "name": "X",
        "url": "https://x.com/{username}"
    },
    {
        "name": "YouTube",
        "url": "https://www.youtube.com/@{username}"
    },
    {
        "name": "TikTok",
        "url": "https://www.tiktok.com/@{username}"
    },
    {
        "name": "Twitch",
        "url": "https://www.twitch.tv/{username}"
    },
    {
        "name": "Pinterest",
        "url": "https://www.pinterest.com/{username}/"
    }
]


# ============================================================
# SESSION
# ============================================================

def create_session():

    session = requests.Session()

    session.headers.update({
        "User-Agent": USER_AGENT,
        "Accept": (
            "text/html,application/xhtml+xml,"
            "application/xml;q=0.9,image/avif,"
            "image/webp,*/*;q=0.8"
        ),
        "Accept-Language": "en-US,en;q=0.9",
        "Connection": "keep-alive"
    })

    return session


# ============================================================
# USERNAME VALIDATION
# ============================================================

def validate_username(username):

    username = username.strip()

    if not username:

        return False, "Username cannot be empty."

    if len(username) > 100:

        return False, "Username is too long."

    if username.startswith(("http://", "https://")):

        return False, (
            "Enter a username, not a profile URL."
        )

    if any(char.isspace() for char in username):

        return False, (
            "Username cannot contain spaces."
        )

    return True, ""


# ============================================================
# PLATFORM CHECK
# ============================================================

def check_platform(platform, username):

    platform_name = platform["name"]

    url = platform["url"].format(
        username=username
    )

    session = create_session()

    start_time = time.perf_counter()

    result = {
        "platform": platform_name,
        "username": username,
        "url": url,
        "status": "UNKNOWN",
        "http_status": None,
        "response_time_ms": None,
        "reason": ""
    }

    try:

        response = session.get(
            url,
            timeout=12,
            allow_redirects=True
        )

        elapsed = (
            time.perf_counter() - start_time
        ) * 1000

        result["http_status"] = (
            response.status_code
        )

        result["response_time_ms"] = round(
            elapsed,
            2
        )

        final_url = response.url

        # ----------------------------------------------------
        # CLEAR NOT FOUND
        # ----------------------------------------------------

        if response.status_code == 404:

            result["status"] = "NOT FOUND"

            result["reason"] = (
                "Profile returned HTTP 404."
            )

            return result

        # ----------------------------------------------------
        # RATE LIMIT / BLOCK
        # ----------------------------------------------------

        if response.status_code in (
            401,
            403,
            429
        ):

            result["status"] = "BLOCKED"

            result["reason"] = (
                f"Platform returned HTTP "
                f"{response.status_code}."
            )

            return result

        # ----------------------------------------------------
        # SERVER ERROR
        # ----------------------------------------------------

        if response.status_code >= 500:

            result["status"] = "UNKNOWN"

            result["reason"] = (
                f"Platform returned HTTP "
                f"{response.status_code}."
            )

            return result

        # ----------------------------------------------------
        # REDIRECT ANALYSIS
        # ----------------------------------------------------

        if final_url:

            normalized_requested = url.rstrip(
                "/"
            ).lower()

            normalized_final = final_url.rstrip(
                "/"
            ).lower()

            if (
                normalized_requested
                != normalized_final
                and response.history
            ):

                # Some platforms redirect nonexistent
                # profiles to login/home pages.
                suspicious_redirects = (
                    "/login",
                    "/signin",
                    "/accounts/login",
                    "/auth"
                )

                if any(
                    item in normalized_final
                    for item in suspicious_redirects
                ):

                    result["status"] = "UNKNOWN"

                    result["reason"] = (
                        "Platform redirected the "
                        "request to an authentication page."
                    )

                    return result

        # ----------------------------------------------------
        # PLATFORM-SPECIFIC NOT FOUND SIGNALS
        # ----------------------------------------------------

        body = response.text[:500000].lower()

        not_found_signatures = {

            "GitHub": [
                "this is not the web page you are looking for",
                "page not found"
            ],

            "Reddit": [
                "page not found",
                "this page is unavailable"
            ],

            "Twitch": [
                "sorry",
                "this content is unavailable"
            ],

            "Steam": [
                "the specified profile could not be found"
            ]
        }

        signatures = not_found_signatures.get(
            platform_name,
            []
        )

        for signature in signatures:

            if signature in body:

                result["status"] = "NOT FOUND"

                result["reason"] = (
                    "Known platform response "
                    "indicates that the profile "
                    "does not exist."
                )

                return result

        # ----------------------------------------------------
        # SUCCESS / POSSIBLE MATCH
        # ----------------------------------------------------

        if 200 <= response.status_code < 300:

            result["status"] = "FOUND"

            result["reason"] = (
                "Public profile URL returned "
                "a successful response."
            )

            return result

        # ----------------------------------------------------
        # OTHER
        # ----------------------------------------------------

        result["status"] = "UNKNOWN"

        result["reason"] = (
            "Response could not be reliably classified."
        )

    except requests.Timeout:

        result["status"] = "UNKNOWN"

        result["reason"] = (
            "Request timed out."
        )

    except requests.ConnectionError:

        result["status"] = "UNKNOWN"

        result["reason"] = (
            "Connection failed."
        )

    except requests.RequestException as error:

        result["status"] = "UNKNOWN"

        result["reason"] = (
            f"Request error: {error}"
        )

    except Exception as error:

        result["status"] = "UNKNOWN"

        result["reason"] = (
            f"Unexpected error: {error}"
        )

    return result


# ============================================================
# SEARCH USERNAME
# ============================================================

def search_username(username):

    results = []

    print(
        f"\n[+] Searching {len(PLATFORMS)} platforms..."
    )

    print(
        "[+] Using public profile endpoints."
    )

    print()

    with ThreadPoolExecutor(
        max_workers=6
    ) as executor:

        futures = {
            executor.submit(
                check_platform,
                platform,
                username
            ): platform["name"]
            for platform in PLATFORMS
        }

        for future in as_completed(futures):

            platform_name = futures[
                future
            ]

            try:

                result = future.result()

                results.append(
                    result
                )

                status = result["status"]

                if status == "FOUND":

                    symbol = "[+]"

                elif status == "NOT FOUND":

                    symbol = "[-]"

                elif status == "BLOCKED":

                    symbol = "[!]"

                else:

                    symbol = "[?]"

                print(
                    f"{symbol} "
                    f"{platform_name:<12} "
                    f"{status}"
                )

            except Exception as error:

                results.append({
                    "platform":
                        platform_name,
                    "username":
                        username,
                    "url":
                        "",
                    "status":
                        "UNKNOWN",
                    "http_status":
                        None,
                    "response_time_ms":
                        None,
                    "reason":
                        str(error)
                })

                print(
                    f"[?] "
                    f"{platform_name:<12} "
                    f"UNKNOWN"
                )

    # Keep the original platform order.
    platform_order = {
        platform["name"]: index
        for index, platform
        in enumerate(PLATFORMS)
    }

    results.sort(
        key=lambda item:
            platform_order.get(
                item["platform"],
                999
            )
    )

    return results


# ============================================================
# DISPLAY RESULTS
# ============================================================

def display_results(username, results):

    print("\n")
    print("=" * 75)
    print("                    USERNAME INTELLIGENCE")
    print("=" * 75)

    print(
        f"\nTarget Username: {username}"
    )

    print(
        f"Platforms Checked: {len(results)}"
    )

    found = sum(
        1
        for result in results
        if result["status"] == "FOUND"
    )

    not_found = sum(
        1
        for result in results
        if result["status"] == "NOT FOUND"
    )

    blocked = sum(
        1
        for result in results
        if result["status"] == "BLOCKED"
    )

    unknown = sum(
        1
        for result in results
        if result["status"] == "UNKNOWN"
    )

    print(
        f"Found: {found} | "
        f"Not Found: {not_found} | "
        f"Blocked: {blocked} | "
        f"Unknown: {unknown}"
    )

    print("\n" + "-" * 75)

    for result in results:

        status = result["status"]

        if status == "FOUND":

            symbol = "[+]"

        elif status == "NOT FOUND":

            symbol = "[-]"

        elif status == "BLOCKED":

            symbol = "[!]"

        else:

            symbol = "[?]"

        print(
            f"\n{symbol} "
            f"{result['platform']}"
        )

        print(
            f"    Status : {status}"
        )

        print(
            f"    URL    : {result['url']}"
        )

        if result["http_status"]:

            print(
                f"    HTTP   : "
                f"{result['http_status']}"
            )

        if result["response_time_ms"]:

            print(
                f"    Time   : "
                f"{result['response_time_ms']} ms"
            )

        if result["reason"]:

            print(
                f"    Info   : "
                f"{result['reason']}"
            )

    print("\n" + "-" * 75)

    print(
        "\n[!] FOUND means the public endpoint responded "
        "as if a profile exists."
    )

    print(
        "[!] It does NOT prove that the profile belongs "
        "to a particular person."
    )

    print(
        "[!] BLOCKED/UNKNOWN results require manual "
        "verification."
    )


# ============================================================
# SAVE REPORT
# ============================================================

def save_report(username, results):

    os.makedirs(
        "reports",
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    safe_username = re.sub(
        r"[^a-zA-Z0-9_.-]",
        "_",
        username
    )

    filename = (
        f"reports/username_"
        f"{safe_username}_"
        f"{timestamp}.json"
    )

    report = {

        "tool":
            "Shield OSINT",

        "module":
            "Username Intelligence",

        "timestamp":
            datetime.now().isoformat(),

        "target":
            username,

        "platforms_checked":
            len(results),

        "results":
            results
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


# ============================================================
# MAIN MODULE FUNCTION
# ============================================================

def run_username_intelligence():

    print("\n")
    print("=" * 75)
    print("                    SHIELD OSINT")
    print("                 USERNAME INTELLIGENCE")
    print("=" * 75)

    username = input(
        "\nEnter username: "
    ).strip()

    valid, error_message = (
        validate_username(username)
    )

    if not valid:

        print(
            f"\n[!] {error_message}"
        )

        return

    print(
        "\n[+] Target:"
        f" {username}"
    )

    print(
        "[+] Initializing username search..."
    )

    try:

        results = search_username(
            username
        )

        display_results(
            username,
            results
        )

        report = save_report(
            username,
            results
        )

        print(
            "\n[+] JSON report saved:"
        )

        print(
            f"    {report}"
        )

    except KeyboardInterrupt:

        print(
            "\n\n[!] Search cancelled."
        )

    except Exception as error:

        print(
            f"\n[!] Username Intelligence error:"
            f" {error}"
        )