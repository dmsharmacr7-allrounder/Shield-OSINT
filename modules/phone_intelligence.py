import json
import os
from datetime import datetime

import phonenumbers
from phonenumbers import (
    carrier,
    geocoder,
    number_type,
    PhoneNumberType,
    timezone,
)


def parse_phone_number(raw_number):

    try:
        parsed = phonenumbers.parse(
            raw_number,
            None
        )

        return parsed

    except phonenumbers.NumberParseException as error:

        raise ValueError(
            f"Invalid phone number: {error}"
        )


def get_number_type(parsed):

    type_value = number_type(parsed)

    types = {
        PhoneNumberType.FIXED_LINE: "Fixed Line",
        PhoneNumberType.MOBILE: "Mobile",
        PhoneNumberType.FIXED_LINE_OR_MOBILE:
            "Fixed Line / Mobile",
        PhoneNumberType.TOLL_FREE: "Toll Free",
        PhoneNumberType.PREMIUM_RATE: "Premium Rate",
        PhoneNumberType.SHARED_COST: "Shared Cost",
        PhoneNumberType.VOIP: "VoIP",
        PhoneNumberType.PERSONAL_NUMBER:
            "Personal Number",
        PhoneNumberType.PAGER: "Pager",
        PhoneNumberType.UAN: "UAN",
        PhoneNumberType.VOICEMAIL: "Voicemail",
        PhoneNumberType.UNKNOWN: "Unknown",
    }

    return types.get(
        type_value,
        "Unknown"
    )


def analyze_phone_number(raw_number):

    parsed = parse_phone_number(
        raw_number
    )

    valid = phonenumbers.is_valid_number(
        parsed
    )

    possible = phonenumbers.is_possible_number(
        parsed
    )

    country_code = (
        parsed.country_code
    )

    national_number = (
        parsed.national_number
    )

    region = geocoder.description_for_number(
        parsed,
        "en"
    )

    carrier_name = carrier.name_for_number(
        parsed,
        "en"
    )

    timezones = timezone.time_zones_for_number(
        parsed
    )

    number_type_name = get_number_type(
        parsed
    )

    formatted_international = (
        phonenumbers.format_number(
            parsed,
            phonenumbers.PhoneNumberFormat.INTERNATIONAL
        )
    )

    formatted_national = (
        phonenumbers.format_number(
            parsed,
            phonenumbers.PhoneNumberFormat.NATIONAL
        )
    )

    e164 = phonenumbers.format_number(
        parsed,
        phonenumbers.PhoneNumberFormat.E164
    )

    region_code = (
        phonenumbers.region_code_for_number(
            parsed
        )
    )

    return {
        "input": raw_number,
        "international_format":
            formatted_international,
        "national_format":
            formatted_national,
        "e164_format":
            e164,
        "country_code":
            country_code,
        "region_code":
            region_code,
        "possible":
            possible,
        "valid":
            valid,
        "type":
            number_type_name,
        "region":
            region or "Unknown",
        "carrier":
            carrier_name or "Unknown",
        "timezones":
            list(timezones),
        "national_number":
            str(national_number),
    }


def display_results(result):

    print("\n" + "=" * 70)
    print("                  PHONE NUMBER INTELLIGENCE")
    print("=" * 70)

    print("\n[ NUMBER ]")

    print(
        f"  Input         : "
        f"{result['input']}"
    )

    print(
        f"  International : "
        f"{result['international_format']}"
    )

    print(
        f"  National      : "
        f"{result['national_format']}"
    )

    print(
        f"  E.164         : "
        f"{result['e164_format']}"
    )

    print("\n[ VALIDATION ]")

    print(
        f"  Possible : "
        f"{'YES' if result['possible'] else 'NO'}"
    )

    print(
        f"  Valid    : "
        f"{'YES' if result['valid'] else 'NO'}"
    )

    print("\n[ NUMBER INFORMATION ]")

    print(
        f"  Country Code : "
        f"+{result['country_code']}"
    )

    print(
        f"  Region Code  : "
        f"{result['region_code'] or 'Unknown'}"
    )

    print(
        f"  Region       : "
        f"{result['region']}"
    )

    print(
        f"  Type         : "
        f"{result['type']}"
    )

    print(
        f"  Carrier      : "
        f"{result['carrier']}"
    )

    print("\n[ TIMEZONE ]")

    if result["timezones"]:

        for timezone_name in result["timezones"]:

            print(
                f"  {timezone_name}"
            )

    else:

        print(
            "  Unknown"
        )

    print(
        "\n[!] Carrier and geographic information "
        "comes from numbering metadata and may not "
        "identify the current subscriber."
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
        f"reports/phone_"
        f"{timestamp}.json"
    )

    report = {
        "tool": "Shield OSINT",
        "module": "Phone Number Intelligence",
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


def run_phone_intelligence():

    print("\n" + "=" * 70)
    print("                  SHIELD OSINT")
    print("              PHONE NUMBER INTELLIGENCE")
    print("=" * 70)

    raw_number = input(
        "\nEnter phone number "
        "(include country code, e.g. +91...): "
    ).strip()

    if not raw_number:

        print(
            "\n[!] Phone number cannot be empty."
        )

        return

    print(
        "\n[+] Parsing number..."
    )

    print(
        "[+] Checking numbering metadata..."
    )

    print(
        "[+] Determining number type..."
    )

    print(
        "[+] Checking geographic metadata..."
    )

    try:

        result = analyze_phone_number(
            raw_number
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
            f"\n[!] Phone Intelligence error: {error}"
        )