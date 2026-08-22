import json
import os
import socket
from datetime import datetime

import requests


IPINFO_URL = "https://ipinfo.io"


def is_valid_ip(ip):

    try:
        socket.inet_pton(
            socket.AF_INET,
            ip
        )
        return True

    except OSError:
        pass

    try:
        socket.inet_pton(
            socket.AF_INET6,
            ip
        )
        return True

    except OSError:
        return False


def get_reverse_dns(ip):

    try:

        hostname = socket.gethostbyaddr(ip)[0]

        return hostname

    except Exception:

        return None


def get_ip_information(ip):

    url = f"{IPINFO_URL}/{ip}/json"

    response = requests.get(
        url,
        timeout=15,
        headers={
            "User-Agent": "ShieldOSINT/1.0"
        }
    )

    response.raise_for_status()

    return response.json()


def analyze_ip(ip):

    result = {
        "ip": ip,
        "reverse_dns": get_reverse_dns(ip),
        "ipinfo": {}
    }

    try:

        result["ipinfo"] = get_ip_information(ip)

    except Exception as error:

        result["ipinfo"] = {
            "error": str(error)
        }

    return result


def display_results(result):

    print("\n" + "=" * 70)
    print("                     IP INTELLIGENCE")
    print("=" * 70)

    ip = result["ip"]

    print(f"\nIP Address : {ip}")

    print("\n[ REVERSE DNS ]")

    reverse_dns = result.get(
        "reverse_dns"
    )

    if reverse_dns:

        print(
            f"  Hostname: {reverse_dns}"
        )

    else:

        print(
            "  No reverse DNS hostname found."
        )

    data = result.get(
        "ipinfo",
        {}
    )

    if data.get("error"):

        print(
            f"\n[!] IP information error:"
            f" {data['error']}"
        )

        return

    print("\n[ NETWORK INFORMATION ]")

    print(
        f"  Hostname     : "
        f"{data.get('hostname', 'N/A')}"
    )

    print(
        f"  Organization : "
        f"{data.get('org', 'N/A')}"
    )

    print(
        f"  ASN          : "
        f"{data.get('asn', 'N/A')}"
    )

    print(
        f"  Country      : "
        f"{data.get('country', 'N/A')}"
    )

    print(
        f"  Region       : "
        f"{data.get('region', 'N/A')}"
    )

    print(
        f"  City         : "
        f"{data.get('city', 'N/A')}"
    )

    print(
        f"  Postal       : "
        f"{data.get('postal', 'N/A')}"
    )

    print(
        f"  Timezone     : "
        f"{data.get('timezone', 'N/A')}"
    )

    print("\n[ LOCATION ]")

    location = data.get(
        "loc"
    )

    if location:

        print(
            f"  Coordinates: {location}"
        )

        print(
            "  Note: location is approximate."
        )

    else:

        print(
            "  Location unavailable."
        )

    print("\n[ NETWORK RANGE ]")

    print(
        f"  Anycast: "
        f"{data.get('anycast', 'N/A')}"
    )


def save_report(result):

    os.makedirs(
        "reports",
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    safe_ip = (
        result["ip"]
        .replace(":", "_")
        .replace(".", "_")
    )

    filename = (
        f"reports/ip_{safe_ip}_"
        f"{timestamp}.json"
    )

    report = {
        "tool": "Shield OSINT",
        "module": "IP Intelligence",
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


def run_ip_intelligence():

    print("\n" + "=" * 70)
    print("                  SHIELD OSINT")
    print("                   IP INTELLIGENCE")
    print("=" * 70)

    ip = input(
        "\nEnter IP address: "
    ).strip()

    if not ip:

        print(
            "\n[!] IP address cannot be empty."
        )

        return

    if not is_valid_ip(ip):

        print(
            "\n[!] Invalid IPv4/IPv6 address."
        )

        return

    print(
        f"\n[+] Target IP: {ip}"
    )

    print(
        "[+] Performing reverse DNS lookup..."
    )

    print(
        "[+] Gathering public IP information..."
    )

    try:

        result = analyze_ip(
            ip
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
            f"\n[!] IP Intelligence error: {error}"
        )