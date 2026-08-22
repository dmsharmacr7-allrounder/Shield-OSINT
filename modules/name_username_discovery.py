import json
import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

from modules.username_intelligence import (
    PLATFORMS,
    check_platform
)


# ============================================================
# CONFIGURATION
# ============================================================

MAX_CANDIDATES = 30
MAX_WORKERS = 6


# ============================================================
# NAME VALIDATION
# ============================================================

def validate_name(name):

    name = name.strip()

    if not name:
        return False, "Name cannot be empty."

    if len(name) > 100:
        return False, "Name is too long."

    if not re.match(
        r"^[a-zA-Z\s.'-]+$",
        name
    ):
        return False, (
            "Name contains unsupported characters."
        )

    return True, ""


def clean_name(name):

    return re.sub(
        r"[^a-zA-Z0-9]",
        "",
        name.lower()
    )


# ============================================================
# USERNAME GENERATION
# ============================================================

def generate_usernames(
    full_name,
    nickname="",
    birth_year=""
):

    candidates = set()

    parts = [
        clean_name(part)
        for part in full_name.split()
        if clean_name(part)
    ]

    if not parts:
        return []

    first = parts[0]
    last = parts[-1]

    middle_parts = parts[1:-1]

    middle = ""

    if middle_parts:
        middle = middle_parts[0]

    # --------------------------------------------------------
    # BASIC COMBINATIONS
    # --------------------------------------------------------

    candidates.add(first)

    if len(parts) >= 2:

        candidates.update([
            first + last,
            last + first,

            first + "_" + last,
            first + "." + last,

            last + "_" + first,
            last + "." + first,

            first[0] + last,
            first + last[0],

            first[0] + "_" + last,
            first[0] + "." + last,

            first + "_" + last[0],
            first + "." + last[0]
        ])

    # --------------------------------------------------------
    # FULL NAME
    # --------------------------------------------------------

    joined = "".join(parts)

    candidates.add(joined)

    candidates.add(
        "_".join(parts)
    )

    candidates.add(
        ".".join(parts)
    )

    # --------------------------------------------------------
    # MIDDLE NAME VARIATIONS
    # --------------------------------------------------------

    if middle:

        candidates.update([
            first + middle + last,

            first + middle[0] + last,

            first + "_" + middle + "_" + last,

            first + "_" + middle[0] + "_" + last,

            first[0] + middle[0] + last
        ])

    # --------------------------------------------------------
    # NICKNAME VARIATIONS
    # --------------------------------------------------------

    nickname = clean_name(
        nickname
    )

    if nickname:

        candidates.add(
            nickname
        )

        if len(parts) >= 2:

            candidates.update([
                nickname + last,
                nickname + "_" + last,
                nickname + "." + last,

                first + nickname,
                nickname + first
            ])

    # --------------------------------------------------------
    # BIRTH YEAR VARIATIONS
    # --------------------------------------------------------

    birth_year = str(
        birth_year
    ).strip()

    if (
        birth_year.isdigit()
        and len(birth_year) == 4
    ):

        short_year = birth_year[-2:]

        base_candidates = list(
            candidates
        )

        for candidate in base_candidates:

            if len(candidates) >= (
                MAX_CANDIDATES * 3
            ):
                break

            candidates.add(
                candidate + birth_year
            )

            candidates.add(
                candidate + short_year
            )

    # --------------------------------------------------------
    # REMOVE INVALID / SHORT CANDIDATES
    # --------------------------------------------------------

    cleaned_candidates = []

    for candidate in candidates:

        candidate = candidate.strip(
            "_."
        )

        if len(candidate) < 2:
            continue

        if len(candidate) > 50:
            continue

        cleaned_candidates.append(
            candidate
        )

    # --------------------------------------------------------
    # RANKING
    # --------------------------------------------------------

    def score(candidate):

        value = 0

        if candidate == first:
            value += 100

        if candidate == first + last:
            value += 90

        if candidate == (
            first + "_" + last
        ):
            value += 80

        if candidate == (
            first + "." + last
        ):
            value += 75

        if nickname and candidate == nickname:
            value += 85

        if len(candidate) <= 12:
            value += 10

        return value

    cleaned_candidates = sorted(
        set(cleaned_candidates),
        key=lambda item: (
            -score(item),
            len(item),
            item
        )
    )

    return cleaned_candidates[
        :MAX_CANDIDATES
    ]


# ============================================================
# SEARCH A SINGLE USERNAME
# ============================================================

def search_candidate(candidate):

    results = []

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS
    ) as executor:

        futures = {
            executor.submit(
                check_platform,
                platform,
                candidate
            ): platform
            for platform in PLATFORMS
        }

        for future in as_completed(
            futures
        ):

            try:

                result = future.result()

                results.append(
                    result
                )

            except Exception as error:

                platform = futures[
                    future
                ]

                results.append({
                    "platform":
                        platform["name"],

                    "username":
                        candidate,

                    "url":
                        platform["url"].format(
                            username=candidate
                        ),

                    "status":
                        "UNKNOWN",

                    "http_status":
                        None,

                    "response_time_ms":
                        None,

                    "reason":
                        str(error)
                })

    # Restore platform order.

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
# SEARCH ALL GENERATED CANDIDATES
# ============================================================

def search_name_candidates(candidates):

    all_results = []

    total = len(candidates)

    print(
        f"\n[+] Generated {total} username candidates."
    )

    print(
        f"[+] Searching {len(PLATFORMS)} "
        f"platforms per candidate."
    )

    print(
        "[+] Results marked FOUND are possible "
        "username matches only."
    )

    print()

    for index, candidate in enumerate(
        candidates,
        start=1
    ):

        print(
            f"[{index}/{total}] "
            f"Checking: {candidate}"
        )

        results = search_candidate(
            candidate
        )

        found_results = [
            result
            for result in results
            if result["status"] == "FOUND"
        ]

        if found_results:

            print(
                f"    [+] "
                f"{len(found_results)} possible "
                f"public profile match(es)"
            )

            for result in found_results:

                print(
                    f"        {result['platform']}: "
                    f"{result['url']}"
                )

        else:

            print(
                "    [-] No confirmed public "
                "profile endpoints found."
            )

        all_results.append({
            "candidate": candidate,
            "results": results
        })

    return all_results


# ============================================================
# DISPLAY SUMMARY
# ============================================================

def display_summary(
    full_name,
    nickname,
    birth_year,
    all_results
):

    print("\n")
    print("=" * 75)
    print(
        "             NAME-BASED USERNAME DISCOVERY"
    )
    print("=" * 75)

    print(
        f"\nTarget Name: {full_name}"
    )

    if nickname:

        print(
            f"Nickname: {nickname}"
        )

    if birth_year:

        print(
            f"Birth Year Hint: {birth_year}"
        )

    print(
        f"\nCandidates Tested: "
        f"{len(all_results)}"
    )

    total_found = 0
    candidate_matches = []

    for candidate_data in all_results:

        found = [
            result
            for result
            in candidate_data["results"]
            if result["status"] == "FOUND"
        ]

        if found:

            total_found += len(found)

            candidate_matches.append({
                "candidate":
                    candidate_data["candidate"],

                "matches":
                    found
            })

    print(
        f"Possible Public Profile Matches: "
        f"{total_found}"
    )

    print("\n" + "-" * 75)

    if not candidate_matches:

        print(
            "\nNo possible public profile matches "
            "were detected."
        )

    else:

        for item in candidate_matches:

            print(
                f"\nCandidate: "
                f"{item['candidate']}"
            )

            for match in item["matches"]:

                print(
                    f"  [+] "
                    f"{match['platform']}"
                )

                print(
                    f"      "
                    f"{match['url']}"
                )

    print("\n" + "-" * 75)

    print(
        "\nIMPORTANT:"
    )

    print(
        "A matching username does NOT establish "
        "that an account belongs to the named person."
    )

    print(
        "Results are username-pattern matches and "
        "require independent verification."
    )


# ============================================================
# SAVE REPORT
# ============================================================

def save_report(
    full_name,
    nickname,
    birth_year,
    candidates,
    results
):

    os.makedirs(
        "reports",
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    safe_name = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        full_name
    )

    filename = (
        f"reports/name_discovery_"
        f"{safe_name}_"
        f"{timestamp}.json"
    )

    report = {
        "tool":
            "Shield OSINT",

        "module":
            "Name-Based Username Discovery",

        "timestamp":
            datetime.now().isoformat(),

        "target": {
            "name":
                full_name,

            "nickname":
                nickname,

            "birth_year":
                birth_year
        },

        "candidates":
            candidates,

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
# MODULE ENTRY POINT
# ============================================================

def run_name_username_discovery():

    print("\n")
    print("=" * 75)
    print("                    SHIELD OSINT")
    print(
        "             NAME-BASED USERNAME DISCOVERY"
    )
    print("=" * 75)

    full_name = input(
        "\nEnter person's name: "
    ).strip()

    valid, error = validate_name(
        full_name
    )

    if not valid:

        print(
            f"\n[!] {error}"
        )

        return

    nickname = input(
        "Enter nickname (optional): "
    ).strip()

    birth_year = input(
        "Enter birth year (optional): "
    ).strip()

    if birth_year:

        if not (
            birth_year.isdigit()
            and len(birth_year) == 4
        ):

            print(
                "[!] Invalid birth year ignored."
            )

            birth_year = ""

    print(
        "\n[+] Generating username variations..."
    )

    candidates = generate_usernames(
        full_name,
        nickname,
        birth_year
    )

    print(
        f"[+] {len(candidates)} candidates ready."
    )

    try:

        all_results = search_name_candidates(
            candidates
        )

        display_summary(
            full_name,
            nickname,
            birth_year,
            all_results
        )

        report = save_report(
            full_name,
            nickname,
            birth_year,
            candidates,
            all_results
        )

        print(
            "\n[+] Report saved:"
        )

        print(
            f"    {report}"
        )

    except KeyboardInterrupt:

        print(
            "\n\n[!] Discovery cancelled."
        )

    except Exception as error:

        print(
            "\n[!] Name Discovery error:"
        )

        print(
            f"    {error}"
        )