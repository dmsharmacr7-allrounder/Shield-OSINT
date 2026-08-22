import json
import os
import socket
import ssl
from datetime import datetime
from urllib.parse import urlparse

import dns.resolver
import requests


def normalize_domain(domain):
    domain = domain.strip()

    if "://" in domain:
        domain = urlparse(domain).netloc

    domain = domain.split("/")[0]
    domain = domain.split(":")[0]

    return domain.lower().strip(".")


def get_dns_records(domain, record_type):
    records = []

    try:
        answers = dns.resolver.resolve(domain, record_type)

        for answer in answers:
            records.append(str(answer).rstrip("."))

    except Exception:
        pass

    return records


def get_mx_records(domain):
    records = []

    try:
        answers = dns.resolver.resolve(domain, "MX")

        for answer in answers:
            records.append({
                "priority": answer.preference,
                "server": str(answer.exchange).rstrip(".")
            })

    except Exception:
        pass

    return records


def get_txt_records(domain):
    records = []

    try:
        answers = dns.resolver.resolve(domain, "TXT")

        for answer in answers:
            records.append(
                "".join(
                    part.decode()
                    if isinstance(part, bytes)
                    else part
                    for part in answer.strings
                )
            )

    except Exception:
        pass

    return records


def get_ip_addresses(domain):

    addresses = {
        "IPv4": [],
        "IPv6": []
    }

    addresses["IPv4"] = get_dns_records(domain, "A")
    addresses["IPv6"] = get_dns_records(domain, "AAAA")

    return addresses


def get_nameservers(domain):
    return get_dns_records(domain, "NS")


def get_cname(domain):
    return get_dns_records(domain, "CNAME")


def get_soa(domain):
    return get_dns_records(domain, "SOA")


def get_ssl_information(domain):

    result = {
        "available": False,
        "subject": None,
        "issuer": None,
        "version": None,
        "serial_number": None,
        "not_before": None,
        "not_after": None,
        "san": []
    }

    try:

        context = ssl.create_default_context()

        with socket.create_connection(
            (domain, 443),
            timeout=10
        ) as sock:

            with context.wrap_socket(
                sock,
                server_hostname=domain
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

                result["available"] = True
                result["version"] = secure_socket.version()

                result["subject"] = dict(
                    item[0] for item in certificate.get("subject", [])
                )

                result["issuer"] = dict(
                    item[0] for item in certificate.get("issuer", [])
                )

                result["serial_number"] = certificate.get(
                    "serialNumber"
                )

                result["not_before"] = certificate.get(
                    "notBefore"
                )

                result["not_after"] = certificate.get(
                    "notAfter"
                )

                result["san"] = [
                    value
                    for key, value
                    in certificate.get("subjectAltName", [])
                    if key == "DNS"
                ]

    except Exception as error:

        result["error"] = str(error)

    return result


def get_http_information(domain):

    result = {
        "url": None,
        "status_code": None,
        "final_url": None,
        "server": None,
        "content_type": None,
        "headers": {}
    }

    for scheme in ["https", "http"]:

        url = f"{scheme}://{domain}"

        try:

            response = requests.get(
                url,
                timeout=15,
                allow_redirects=True,
                headers={
                    "User-Agent":
                    "ShieldOSINT/1.0"
                }
            )

            result["url"] = url
            result["status_code"] = response.status_code
            result["final_url"] = response.url

            result["server"] = response.headers.get(
                "Server"
            )

            result["content_type"] = response.headers.get(
                "Content-Type"
            )

            important_headers = [
                "Server",
                "Content-Type",
                "Location",
                "X-Powered-By",
                "Strict-Transport-Security",
                "Content-Security-Policy",
                "X-Frame-Options",
                "X-Content-Type-Options"
            ]

            for header in important_headers:

                if header in response.headers:
                    result["headers"][header] = (
                        response.headers[header]
                    )

            return result

        except requests.RequestException:
            continue

    return result


def get_rdap_information(domain):

    result = {
        "available": False,
        "handle": None,
        "name": None,
        "status": [],
        "events": [],
        "nameservers": []
    }

    try:

        url = (
            "https://rdap.org/domain/"
            + domain
        )

        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": "ShieldOSINT/1.0"
            }
        )

        if response.status_code != 200:
            return result

        data = response.json()

        result["available"] = True
        result["handle"] = data.get("handle")
        result["name"] = data.get("ldhName")
        result["status"] = data.get("status", [])

        for event in data.get("events", []):

            result["events"].append({
                "event": event.get("eventAction"),
                "date": event.get("eventDate")
            })

        for nameserver in data.get(
            "nameservers",
            []
        ):

            name = nameserver.get("ldhName")

            if name:
                result["nameservers"].append(name)

    except Exception as error:

        result["error"] = str(error)

    return result


def analyze_domain(domain):

    domain = normalize_domain(domain)

    result = {
        "domain": domain,

        "dns": {
            "A": get_dns_records(domain, "A"),
            "AAAA": get_dns_records(domain, "AAAA"),
            "CNAME": get_cname(domain),
            "NS": get_nameservers(domain),
            "SOA": get_soa(domain),
            "MX": get_mx_records(domain),
            "TXT": get_txt_records(domain)
        },

        "ssl": get_ssl_information(domain),

        "http": get_http_information(domain),

        "rdap": get_rdap_information(domain)
    }

    return result


def display_list(title, values):

    print(f"\n[ {title} ]")

    if not values:
        print("  None found.")
        return

    for value in values:

        if isinstance(value, dict):

            print(
                "  "
                + " | ".join(
                    f"{key}: {item}"
                    for key, item in value.items()
                )
            )

        else:
            print(f"  {value}")


def display_results(result):

    print("\n" + "=" * 70)
    print("                    DOMAIN INTELLIGENCE")
    print("=" * 70)

    print(f"\nDomain: {result['domain']}")

    dns = result["dns"]

    display_list(
        "IPv4",
        dns["A"]
    )

    display_list(
        "IPv6",
        dns["AAAA"]
    )

    display_list(
        "CNAME",
        dns["CNAME"]
    )

    display_list(
        "NAMESERVERS",
        dns["NS"]
    )

    display_list(
        "MX RECORDS",
        dns["MX"]
    )

    display_list(
        "TXT RECORDS",
        dns["TXT"]
    )

    display_list(
        "SOA",
        dns["SOA"]
    )

    print("\n[ SSL CERTIFICATE ]")

    ssl_info = result["ssl"]

    if ssl_info.get("available"):

        print(
            f"  TLS Version : "
            f"{ssl_info.get('version')}"
        )

        print(
            f"  Subject     : "
            f"{ssl_info.get('subject')}"
        )

        print(
            f"  Issuer      : "
            f"{ssl_info.get('issuer')}"
        )

        print(
            f"  Valid From  : "
            f"{ssl_info.get('not_before')}"
        )

        print(
            f"  Valid Until : "
            f"{ssl_info.get('not_after')}"
        )

        if ssl_info.get("san"):
            print("  SAN:")

            for name in ssl_info["san"]:
                print(f"    - {name}")

    else:
        print("  SSL information unavailable.")

    print("\n[ HTTP INFORMATION ]")

    http_info = result["http"]

    print(
        f"  Status Code : "
        f"{http_info.get('status_code')}"
    )

    print(
        f"  Final URL   : "
        f"{http_info.get('final_url')}"
    )

    print(
        f"  Server      : "
        f"{http_info.get('server')}"
    )

    print(
        f"  Content     : "
        f"{http_info.get('content_type')}"
    )

    print("\n[ RDAP INFORMATION ]")

    rdap = result["rdap"]

    if rdap.get("available"):

        print(
            f"  Name   : "
            f"{rdap.get('name')}"
        )

        print(
            f"  Handle : "
            f"{rdap.get('handle')}"
        )

        display_list(
            "RDAP STATUS",
            rdap.get("status", [])
        )

        print("\n  RDAP EVENTS:")

        for event in rdap.get("events", []):

            print(
                f"    {event.get('event')} : "
                f"{event.get('date')}"
            )

    else:
        print("  RDAP information unavailable.")


def save_report(result):

    os.makedirs(
        "reports",
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    domain = result["domain"].replace(
        ".",
        "_"
    )

    filename = (
        f"reports/domain_{domain}_"
        f"{timestamp}.json"
    )

    report = {
        "tool": "Shield OSINT",
        "module": "Domain Intelligence",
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


def run_domain_intelligence():

    print("\n" + "=" * 70)
    print("                  SHIELD OSINT")
    print("                 DOMAIN INTELLIGENCE")
    print("=" * 70)

    domain = input(
        "\nEnter domain: "
    ).strip()

    if not domain:

        print(
            "\n[!] Domain cannot be empty."
        )

        return

    domain = normalize_domain(domain)

    print(
        f"\n[+] Target: {domain}"
    )

    print("[+] Gathering DNS records...")
    print("[+] Checking nameservers...")
    print("[+] Checking MX records...")
    print("[+] Checking SSL certificate...")
    print("[+] Checking HTTP information...")
    print("[+] Querying RDAP...")

    try:

        result = analyze_domain(
            domain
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
            "\n\n[!] Scan cancelled."
        )

    except Exception as error:

        print(
            f"\n[!] Domain Intelligence error: {error}"
        )