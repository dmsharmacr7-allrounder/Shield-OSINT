import json
import os
import socket
import ssl
from datetime import datetime
from urllib.parse import parse_qs, urlparse

import requests


USER_AGENT = "ShieldOSINT/1.0"


def normalize_url(url):
    url = url.strip()

    if not url:
        return None

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    return url


def resolve_hostname(hostname):

    addresses = []

    try:

        results = socket.getaddrinfo(
            hostname,
            None
        )

        for result in results:

            address = result[4][0]

            if address not in addresses:
                addresses.append(address)

    except socket.gaierror:
        pass

    return addresses


def get_ssl_information(hostname, port=443):

    result = {
        "available": False,
        "protocol": None,
        "subject": None,
        "issuer": None,
        "valid_from": None,
        "valid_until": None,
        "san": []
    }

    try:

        context = ssl.create_default_context()

        with socket.create_connection(
            (hostname, port),
            timeout=10
        ) as raw_socket:

            with context.wrap_socket(
                raw_socket,
                server_hostname=hostname
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

                result["available"] = True

                result["protocol"] = (
                    secure_socket.version()
                )

                result["subject"] = dict(
                    item[0]
                    for item in certificate.get(
                        "subject",
                        []
                    )
                )

                result["issuer"] = dict(
                    item[0]
                    for item in certificate.get(
                        "issuer",
                        []
                    )
                )

                result["valid_from"] = (
                    certificate.get("notBefore")
                )

                result["valid_until"] = (
                    certificate.get("notAfter")
                )

                result["san"] = [
                    value
                    for key, value in certificate.get(
                        "subjectAltName",
                        []
                    )
                    if key == "DNS"
                ]

    except Exception as error:

        result["error"] = str(error)

    return result


def get_http_information(url):

    result = {
        "status_code": None,
        "final_url": None,
        "content_type": None,
        "server": None,
        "headers": {},
        "redirects": []
    }

    try:

        response = requests.get(
            url,
            timeout=15,
            allow_redirects=True,
            headers={
                "User-Agent": USER_AGENT
            }
        )

        result["status_code"] = (
            response.status_code
        )

        result["final_url"] = response.url

        result["content_type"] = (
            response.headers.get(
                "Content-Type"
            )
        )

        result["server"] = (
            response.headers.get(
                "Server"
            )
        )

        important_headers = [
            "Server",
            "Content-Type",
            "Location",
            "X-Powered-By",
            "Strict-Transport-Security",
            "Content-Security-Policy",
            "X-Frame-Options",
            "X-Content-Type-Options",
            "Referrer-Policy"
        ]

        for header in important_headers:

            if header in response.headers:

                result["headers"][header] = (
                    response.headers[header]
                )

        for redirect in response.history:

            result["redirects"].append({
                "status": redirect.status_code,
                "url": redirect.url,
                "location":
                    redirect.headers.get(
                        "Location"
                    )
            })

    except requests.RequestException as error:

        result["error"] = str(error)

    return result


def analyze_url(target):

    url = normalize_url(target)

    if not url:
        raise ValueError(
            "URL cannot be empty."
        )

    parsed = urlparse(url)

    if not parsed.hostname:
        raise ValueError(
            "Unable to determine hostname."
        )

    hostname = parsed.hostname

    if parsed.port:

        port = parsed.port

    elif parsed.scheme.lower() == "https":

        port = 443

    else:

        port = 80

    query_parameters = parse_qs(
        parsed.query,
        keep_blank_values=True
    )

    result = {
        "input": target,

        "url": url,

        "structure": {
            "scheme": parsed.scheme,
            "hostname": hostname,
            "port": port,
            "path": parsed.path or "/",
            "query": parsed.query,
            "fragment_present":
                bool(parsed.fragment),
            "username_present":
                bool(parsed.username),
            "query_parameters": {
                key: values
                for key, values
                in query_parameters.items()
            }
        },

        "dns": {
            "addresses":
                resolve_hostname(hostname)
        },

        "http":
            get_http_information(url),

        "ssl":
            get_ssl_information(
                hostname,
                port
            )
            if parsed.scheme.lower() == "https"
            else {
                "available": False,
                "reason":
                    "URL does not use HTTPS."
            }
    }

    return result


def display_results(result):

    print("\n" + "=" * 70)
    print("                       URL ANALYSIS")
    print("=" * 70)

    print("\n[ URL ]")

    print(
        f"  Input : "
        f"{result['input']}"
    )

    print(
        f"  URL   : "
        f"{result['url']}"
    )

    structure = result["structure"]

    print("\n[ URL STRUCTURE ]")

    print(
        f"  Scheme   : "
        f"{structure['scheme']}"
    )

    print(
        f"  Hostname : "
        f"{structure['hostname']}"
    )

    print(
        f"  Port     : "
        f"{structure['port']}"
    )

    print(
        f"  Path     : "
        f"{structure['path']}"
    )

    if structure["query"]:

        print(
            f"  Query    : "
            f"{structure['query']}"
        )

    else:

        print(
            "  Query    : None"
        )

    print(
        f"  Fragment : "
        f"{'Present' if structure['fragment_present'] else 'None'}"
    )

    print(
        f"  Embedded username: "
        f"{'Yes' if structure['username_present'] else 'No'}"
    )

    print("\n[ DNS RESOLUTION ]")

    addresses = result["dns"]["addresses"]

    if addresses:

        for address in addresses:

            print(
                f"  {address}"
            )

    else:

        print(
            "  No addresses resolved."
        )

    print("\n[ HTTP INFORMATION ]")

    http = result["http"]

    if http.get("error"):

        print(
            f"  Error: "
            f"{http['error']}"
        )

    else:

        print(
            f"  Status Code : "
            f"{http.get('status_code')}"
        )

        print(
            f"  Final URL   : "
            f"{http.get('final_url')}"
        )

        print(
            f"  Content Type: "
            f"{http.get('content_type') or 'N/A'}"
        )

        print(
            f"  Server      : "
            f"{http.get('server') or 'N/A'}"
        )

    print("\n[ REDIRECTS ]")

    redirects = http.get(
        "redirects",
        []
    )

    if redirects:

        for redirect in redirects:

            print(
                f"  {redirect['status']} "
                f"{redirect['url']}"
            )

    else:

        print(
            "  No redirects detected."
        )

    print("\n[ SECURITY HEADERS ]")

    headers = http.get(
        "headers",
        {}
    )

    security_headers = [
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Referrer-Policy"
    ]

    found = False

    for header in security_headers:

        if header in headers:

            found = True

            print(
                f"  [+] {header}: "
                f"{headers[header]}"
            )

    if not found:

        print(
            "  No selected security headers detected."
        )

    print("\n[ TLS / SSL ]")

    ssl_info = result["ssl"]

    if ssl_info.get("available"):

        print(
            f"  Protocol : "
            f"{ssl_info.get('protocol')}"
        )

        print(
            f"  Subject  : "
            f"{ssl_info.get('subject')}"
        )

        print(
            f"  Issuer   : "
            f"{ssl_info.get('issuer')}"
        )

        print(
            f"  Valid From : "
            f"{ssl_info.get('valid_from')}"
        )

        print(
            f"  Valid Until: "
            f"{ssl_info.get('valid_until')}"
        )

    else:

        print(
            "  TLS information unavailable."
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
        f"reports/url_"
        f"{timestamp}.json"
    )

    report = {
        "tool": "Shield OSINT",
        "module": "URL Analysis",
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


def run_url_analysis():

    print("\n" + "=" * 70)
    print("                    SHIELD OSINT")
    print("                      URL ANALYSIS")
    print("=" * 70)

    target = input(
        "\nEnter URL: "
    ).strip()

    if not target:

        print(
            "\n[!] URL cannot be empty."
        )

        return

    print(
        "\n[+] Parsing URL..."
    )

    print(
        "[+] Resolving hostname..."
    )

    print(
        "[+] Checking HTTP information..."
    )

    print(
        "[+] Checking redirects..."
    )

    print(
        "[+] Checking TLS information..."
    )

    try:

        result = analyze_url(
            target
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
            f"\n[!] URL Analysis error: {error}"
        )