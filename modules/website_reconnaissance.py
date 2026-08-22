import json
import os
import re
import socket
import ssl
from datetime import datetime
from urllib.parse import urljoin, urlparse

import requests


USER_AGENT = "ShieldOSINT/1.0"


def normalize_url(target):
    target = target.strip()

    if not target:
        return None

    if not target.startswith(("http://", "https://")):
        target = "https://" + target

    return target.rstrip("/")


def get_response(url):
    try:
        return requests.get(
            url,
            timeout=15,
            allow_redirects=True,
            headers={
                "User-Agent": USER_AGENT
            }
        )
    except requests.RequestException:
        return None


def get_headers(response):
    important = [
        "Server",
        "Content-Type",
        "Content-Length",
        "Location",
        "X-Powered-By",
        "X-Generator",
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Referrer-Policy",
        "Permissions-Policy"
    ]

    headers = {}

    for name in important:
        if name in response.headers:
            headers[name] = response.headers[name]

    return headers


def get_redirect_chain(response):
    chain = []

    for item in response.history:
        chain.append({
            "status": item.status_code,
            "url": item.url,
            "location": item.headers.get("Location")
        })

    chain.append({
        "status": response.status_code,
        "url": response.url,
        "location": None
    })

    return chain


def check_public_file(base_url, filename):
    url = urljoin(base_url + "/", filename)

    try:
        response = requests.get(
            url,
            timeout=10,
            allow_redirects=True,
            headers={
                "User-Agent": USER_AGENT
            }
        )

        return {
            "url": response.url,
            "status": response.status_code,
            "available": response.status_code == 200
        }

    except requests.RequestException as error:
        return {
            "url": url,
            "status": None,
            "available": False,
            "error": str(error)
        }


def extract_technology_indicators(response):
    technologies = set()

    headers = response.headers

    server = headers.get("Server", "")
    powered_by = headers.get("X-Powered-By", "")
    generator = headers.get("X-Generator", "")

    if server:
        technologies.add(
            f"Server: {server}"
        )

    if powered_by:
        technologies.add(
            f"X-Powered-By: {powered_by}"
        )

    if generator:
        technologies.add(
            f"Generator: {generator}"
        )

    html = response.text[:500000].lower()

    signatures = {
        "WordPress": [
            "/wp-content/",
            "/wp-includes/",
            "wp-json"
        ],
        "Joomla": [
            "/media/system/",
            "joomla"
        ],
        "Drupal": [
            "drupal.settings",
            "/sites/default/"
        ],
        "Shopify": [
            "cdn.shopify.com",
            "shopify"
        ],
        "React": [
            "__react",
            "react-dom"
        ],
        "Next.js": [
            "__next_data__",
            "/_next/"
        ],
        "Vue.js": [
            "vue.js",
            "vue.min.js"
        ],
        "Angular": [
            "ng-version",
            "angular"
        ],
        "Bootstrap": [
            "bootstrap.min.css",
            "bootstrap.css"
        ],
        "jQuery": [
            "jquery.min.js",
            "jquery.js"
        ]
    }

    for technology, patterns in signatures.items():

        for pattern in patterns:

            if pattern in html:
                technologies.add(technology)
                break

    return sorted(technologies)


def get_ssl_information(hostname):

    result = {
        "available": False,
        "version": None,
        "subject": None,
        "issuer": None,
        "not_before": None,
        "not_after": None,
        "san": []
    }

    try:

        context = ssl.create_default_context()

        with socket.create_connection(
            (hostname, 443),
            timeout=10
        ) as raw_socket:

            with context.wrap_socket(
                raw_socket,
                server_hostname=hostname
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

                result["available"] = True
                result["version"] = secure_socket.version()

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

                result["not_before"] = certificate.get(
                    "notBefore"
                )

                result["not_after"] = certificate.get(
                    "notAfter"
                )

                result["san"] = [
                    value
                    for key, value
                    in certificate.get(
                        "subjectAltName",
                        []
                    )
                    if key == "DNS"
                ]

    except Exception as error:

        result["error"] = str(error)

    return result


def analyze_website(target):

    url = normalize_url(target)

    if not url:
        raise ValueError("Website URL cannot be empty.")

    response = get_response(url)

    if response is None:
        raise ConnectionError(
            "Unable to connect to the website."
        )

    parsed = urlparse(response.url)

    base_url = (
        f"{parsed.scheme}://{parsed.netloc}"
    )

    result = {
        "target": target,
        "initial_url": url,
        "final_url": response.url,
        "status_code": response.status_code,
        "response_time": None,
        "content_type": response.headers.get(
            "Content-Type"
        ),
        "server": response.headers.get(
            "Server"
        ),
        "headers": get_headers(response),
        "redirect_chain": get_redirect_chain(
            response
        ),
        "technologies": extract_technology_indicators(
            response
        ),
        "robots_txt": check_public_file(
            base_url,
            "robots.txt"
        ),
        "sitemap_xml": check_public_file(
            base_url,
            "sitemap.xml"
        ),
        "ssl": get_ssl_information(
            parsed.hostname
        )
    }

    return result


def display_results(result):

    print("\n" + "=" * 70)
    print("                 WEBSITE RECONNAISSANCE")
    print("=" * 70)

    print(
        f"\nInitial URL : "
        f"{result['initial_url']}"
    )

    print(
        f"Final URL   : "
        f"{result['final_url']}"
    )

    print(
        f"Status Code : "
        f"{result['status_code']}"
    )

    print(
        f"Content Type: "
        f"{result['content_type'] or 'N/A'}"
    )

    print(
        f"Server      : "
        f"{result['server'] or 'N/A'}"
    )

    print("\n[ REDIRECT CHAIN ]")

    for item in result["redirect_chain"]:
        print(
            f"  {item['status']} -> "
            f"{item['url']}"
        )

    print("\n[ HTTP HEADERS ]")

    if result["headers"]:

        for key, value in result["headers"].items():
            print(
                f"  {key}: {value}"
            )

    else:
        print("  No relevant headers found.")

    print("\n[ TECHNOLOGY INDICATORS ]")

    if result["technologies"]:

        for technology in result["technologies"]:
            print(
                f"  [+] {technology}"
            )

    else:
        print("  No obvious indicators found.")

    print("\n[ PUBLIC FILES ]")

    robots = result["robots_txt"]

    print(
        f"  robots.txt : "
        f"{'FOUND' if robots['available'] else 'NOT FOUND'}"
    )

    print(
        f"    {robots['url']}"
    )

    sitemap = result["sitemap_xml"]

    print(
        f"  sitemap.xml: "
        f"{'FOUND' if sitemap['available'] else 'NOT FOUND'}"
    )

    print(
        f"    {sitemap['url']}"
    )

    print("\n[ TLS / SSL ]")

    ssl_info = result["ssl"]

    if ssl_info.get("available"):

        print(
            f"  Protocol : "
            f"{ssl_info.get('version')}"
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
            f"{ssl_info.get('not_before')}"
        )

        print(
            f"  Valid Until: "
            f"{ssl_info.get('not_after')}"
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

    hostname = urlparse(
        result["final_url"]
    ).netloc.replace(
        ":",
        "_"
    )

    filename = (
        f"reports/website_{hostname}_"
        f"{timestamp}.json"
    )

    report = {
        "tool": "Shield OSINT",
        "module": "Website Reconnaissance",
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


def run_website_reconnaissance():

    print("\n" + "=" * 70)
    print("                  SHIELD OSINT")
    print("                WEBSITE RECONNAISSANCE")
    print("=" * 70)

    target = input(
        "\nEnter website: "
    ).strip()

    if not target:

        print(
            "\n[!] Website cannot be empty."
        )

        return

    print(
        "\n[+] Connecting to website..."
    )

    print(
        "[+] Collecting HTTP information..."
    )

    print(
        "[+] Checking redirects..."
    )

    print(
        "[+] Checking public files..."
    )

    print(
        "[+] Detecting technology indicators..."
    )

    print(
        "[+] Checking TLS certificate..."
    )

    try:

        result = analyze_website(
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
            f"\n[!] Website Reconnaissance error: {error}"
        )