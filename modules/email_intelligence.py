import json
import os
import re
import socket
from datetime import datetime

import dns.resolver


EMAIL_REGEX = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)


def validate_email(email):
    return bool(EMAIL_REGEX.match(email))


def extract_domain(email):
    return email.split("@", 1)[1].lower()


def get_mx_records(domain):
    records = []

    try:
        answers = dns.resolver.resolve(domain, "MX")

        for answer in answers:
            records.append({
                "priority": answer.preference,
                "mail_server": str(answer.exchange).rstrip(".")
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


def get_a_records(domain):
    records = []

    try:
        answers = dns.resolver.resolve(domain, "A")

        for answer in answers:
            records.append(str(answer))

    except Exception:
        pass

    return records


def get_aaaa_records(domain):
    records = []

    try:
        answers = dns.resolver.resolve(domain, "AAAA")

        for answer in answers:
            records.append(str(answer))

    except Exception:
        pass

    return records


def get_domain_ip(domain):
    try:
        return socket.gethostbyname(domain)
    except Exception:
        return None


def analyze_email(email):

    email = email.strip()

    result = {
        "email": email,
        "valid_format": validate_email(email),
        "domain": None,
        "domain_ip": None,
        "mx_records": [],
        "a_records": [],
        "aaaa_records": [],
        "txt_records": []
    }

    if not result["valid_format"]:
        return result

    domain = extract_domain(email)

    result["domain"] = domain
    result["domain_ip"] = get_domain_ip(domain)

    result["mx_records"] = get_mx_records(domain)
    result["a_records"] = get_a_records(domain)
    result["aaaa_records"] = get_aaaa_records(domain)
    result["txt_records"] = get_txt_records(domain)

    return result


def display_results(result):

    print("\n" + "=" * 70)
    print("                    EMAIL INTELLIGENCE")
    print("=" * 70)

    print(f"\nEmail       : {result['email']}")
    print(f"Valid       : {result['valid_format']}")

    if not result["valid_format"]:
        print("\n[!] Invalid email format.")
        return

    print(f"Domain      : {result['domain']}")
    print(f"Domain IP   : {result['domain_ip'] or 'Not found'}")

    print("\n[ MX RECORDS ]")

    if result["mx_records"]:
        for mx in result["mx_records"]:
            print(
                f"  Priority {mx['priority']} -> "
                f"{mx['mail_server']}"
            )
    else:
        print("  No MX records found.")

    print("\n[ A RECORDS ]")

    if result["a_records"]:
        for address in result["a_records"]:
            print(f"  {address}")
    else:
        print("  None found.")

    print("\n[ AAAA RECORDS ]")

    if result["aaaa_records"]:
        for address in result["aaaa_records"]:
            print(f"  {address}")
    else:
        print("  None found.")

    print("\n[ TXT RECORDS ]")

    if result["txt_records"]:
        for record in result["txt_records"]:
            print(f"  {record}")
    else:
        print("  None found.")


def save_report(result):

    os.makedirs("reports", exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filename = f"reports/email_{timestamp}.json"

    report = {
        "tool": "Shield OSINT",
        "module": "Email Intelligence",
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


def run_email_intelligence():

    print("\n" + "=" * 70)
    print("                  SHIELD OSINT")
    print("                 EMAIL INTELLIGENCE")
    print("=" * 70)

    email = input("\nEnter email address: ").strip()

    if not email:
        print("\n[!] Email cannot be empty.")
        return

    print("\n[+] Analyzing email...")
    print("[+] Checking format...")
    print("[+] Resolving domain...")
    print("[+] Checking MX records...")
    print("[+] Checking DNS records...")

    result = analyze_email(email)

    display_results(result)

    report = save_report(result)

    print("\n" + "-" * 70)
    print(f"[+] Report saved: {report}")
    print("-" * 70)