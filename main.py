import os
import sys
from datetime import datetime


# ============================================================
# MODULE IMPORTS
# ============================================================

from modules.username_intelligence import (
    run_username_intelligence
)

from modules.email_intelligence import (
    run_email_intelligence
)

from modules.domain_intelligence import (
    run_domain_intelligence
)

from modules.ip_intelligence import (
    run_ip_intelligence
)

from modules.website_reconnaissance import (
    run_website_reconnaissance
)

from modules.image_intelligence import (
    run_image_intelligence
)

from modules.file_metadata import (
    run_file_metadata
)

from modules.phone_intelligence import (
    run_phone_intelligence
)

from modules.url_analysis import (
    run_url_analysis
)

from modules.name_username_discovery import (
    run_name_username_discovery
)


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

APP_NAME = "SHIELD OSINT"
VERSION = "1.0.0"


# ============================================================
# TERMINAL UTILITIES
# ============================================================

def clear_screen():

    os.system(
        "cls" if os.name == "nt" else "clear"
    )


def get_terminal_width():

    try:
        return os.get_terminal_size().columns

    except OSError:
        return 70


def pause():

    print()

    input(
        "[>] Press ENTER to return to the main menu..."
    )


def current_time():

    return datetime.now().strftime(
        "%d %b %Y  |  %H:%M:%S"
    )


# ============================================================
# UI COMPONENTS
# ============================================================

def line(character="─", width=66):

    return character * width


def print_header(title, subtitle=None):

    width = 66

    print()
    print("┌" + "─" * (width - 2) + "┐")

    print(
        "│"
        + title.center(width - 2)
        + "│"
    )

    if subtitle:

        print(
            "│"
            + subtitle.center(width - 2)
            + "│"
        )

    print("└" + "─" * (width - 2) + "┘")
    print()


def print_section(title):

    print()
    print(
        f"┌─[ {title} ]"
        + "─" * max(0, 66 - len(title) - 7)
        + "┐"
    )


def print_section_end():

    print(
        "└"
        + "─" * 64
        + "┘"
    )


def status_message(symbol, message):

    print(
        f"{symbol} {message}"
    )


# ============================================================
# BANNER
# ============================================================

def show_banner():

    print(r"""
 ███████╗██╗  ██╗██╗███████╗██╗     ██████╗
 ██╔════╝██║  ██║██║██╔════╝██║     ██╔══██╗
 ███████╗███████║██║█████╗  ██║     ██║  ██║
 ╚════██║██╔══██║██║██╔══╝  ██║     ██║  ██║
 ███████║██║  ██║██║███████╗███████╗██████╔╝
 ╚══════╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝╚═════╝
""")

    print(
        "        O P E N - S O U R C E   I N T E L L I G E N C E"
    )

    print(
        f"                     VERSION {VERSION}"
    )

    print()

    print(
        "  ──────────────────────────────────────────────────────"
    )

    print(
        f"  SYSTEM STATUS : READY"
    )

    print(
        f"  SESSION       : {current_time()}"
    )

    print(
        "  ──────────────────────────────────────────────────────"
    )


# ============================================================
# MAIN MENU
# ============================================================

def show_menu():

    print()

    # --------------------------------------------------------
    # INTELLIGENCE
    # --------------------------------------------------------

    print(
        "┌─[ INTELLIGENCE ]"
        + "─" * 46
        + "┐"
    )

    print(
        "│                                                          │"
    )

    print(
        "│  [01]  Username Intelligence                            │"
    )

    print(
        "│  [02]  Email Intelligence                               │"
    )

    print(
        "│  [03]  Domain Intelligence                              │"
    )

    print(
        "│  [04]  IP Intelligence                                  │"
    )

    print(
        "│  [05]  Website Reconnaissance                           │"
    )

    print(
        "│                                                          │"
    )

    print(
        "└──────────────────────────────────────────────────────────┘"
    )

    # --------------------------------------------------------
    # ANALYSIS
    # --------------------------------------------------------

    print(
        "┌─[ ANALYSIS ]"
        + "─" * 50
        + "┐"
    )

    print(
        "│                                                          │"
    )

    print(
        "│  [06]  Image Intelligence                               │"
    )

    print(
        "│  [07]  File Metadata Analysis                           │"
    )

    print(
        "│  [08]  Phone Number Intelligence                        │"
    )

    print(
        "│  [09]  URL Analysis                                     │"
    )

    print(
        "│                                                          │"
    )

    print(
        "└──────────────────────────────────────────────────────────┘"
    )

    # --------------------------------------------------------
    # DISCOVERY
    # --------------------------------------------------------

    print(
        "┌─[ DISCOVERY ]"
        + "─" * 49
        + "┐"
    )

    print(
        "│                                                          │"
    )

    print(
        "│  [10]  Name → Username Discovery                        │"
    )

    print(
        "│                                                          │"
    )

    print(
        "└──────────────────────────────────────────────────────────┘"
    )

    # --------------------------------------------------------
    # SYSTEM
    # --------------------------------------------------------

    print(
        "┌─[ SYSTEM ]"
        + "─" * 52
        + "┐"
    )

    print(
        "│                                                          │"
    )

    print(
        "│  [H]   Help                                              │"
    )

    print(
        "│  [C]   Clear Screen                                      │"
    )

    print(
        "│  [0]   Exit                                              │"
    )

    print(
        "│                                                          │"
    )

    print(
        "└──────────────────────────────────────────────────────────┘"
    )

    print()

    print(
        "┌──────────────────────────────────────────────────────────┐"
    )

    print(
        "│  shield-osint >                                          │"
    )

    print(
        "└──────────────────────────────────────────────────────────┘"
    )


# ============================================================
# HELP SCREEN
# ============================================================

def show_help():

    clear_screen()

    print_header(
        "SHIELD OSINT HELP",
        "MODULE OVERVIEW"
    )

    print_section(
        "INTELLIGENCE"
    )

    print(
        "  [01] Username Intelligence"
    )

    print(
        "       Search supported public profile endpoints"
    )

    print(
        "       using an exact username."
    )

    print()

    print(
        "  [02] Email Intelligence"
    )

    print(
        "       Analyze an email address and related"
    )

    print(
        "       publicly available domain information."
    )

    print()

    print(
        "  [03] Domain Intelligence"
    )

    print(
        "       Collect DNS, WHOIS and domain information."
    )

    print()

    print(
        "  [04] IP Intelligence"
    )

    print(
        "       Analyze publicly available IP information."
    )

    print()

    print(
        "  [05] Website Reconnaissance"
    )

    print(
        "       Collect publicly accessible website details."
    )

    print_section_end()

    print_section(
        "ANALYSIS"
    )

    print(
        "  [06] Image Intelligence"
    )

    print(
        "       Extract image metadata, EXIF and hashes."
    )

    print()

    print(
        "  [07] File Metadata Analysis"
    )

    print(
        "       Extract available metadata from files."
    )

    print()

    print(
        "  [08] Phone Number Intelligence"
    )

    print(
        "       Analyze phone numbering metadata."
    )

    print()

    print(
        "  [09] URL Analysis"
    )

    print(
        "       Inspect URL structure, redirects,"
    )

    print(
        "       HTTP information and DNS details."
    )

    print_section_end()

    print_section(
        "DISCOVERY"
    )

    print(
        "  [10] Name → Username Discovery"
    )

    print(
        "       Generate possible username variations"
    )

    print(
        "       from a person's name and search supported"
    )

    print(
        "       public profile endpoints."
    )

    print()

    print(
        "  Note: A matching username does not prove"
    )

    print(
        "  ownership by a particular person."
    )

    print_section_end()

    print()

    print(
        "[!] Use Shield OSINT only for lawful and"
    )

    print(
        "    authorized research involving publicly"
    )

    print(
        "    available information."
    )


# ============================================================
# MODULE RUNNER
# ============================================================

def run_module(module_function, module_name):

    clear_screen()

    print_header(
        module_name,
        "MODULE INITIALIZED"
    )

    status_message(
        "[*]",
        "Preparing module..."
    )

    print()

    try:

        module_function()

    except KeyboardInterrupt:

        print()

        status_message(
            "[!]",
            "Operation cancelled by user."
        )

    except Exception as error:

        print()

        status_message(
            "[!]",
            "Module encountered an error."
        )

        print(
            f"    {error}"
        )

    pause()

    clear_screen()

    show_banner()


# ============================================================
# EXIT SCREEN
# ============================================================

def exit_application():

    clear_screen()

    print()

    print(
        "┌──────────────────────────────────────────────────────────┐"
    )

    print(
        "│                                                          │"
    )

    print(
        "│                 SHIELD OSINT                             │"
    )

    print(
        "│                                                          │"
    )

    print(
        "│              SESSION TERMINATED                          │"
    )

    print(
        "│                                                          │"
    )

    print(
        "└──────────────────────────────────────────────────────────┘"
    )

    print()

    print(
        "[+] Goodbye."
    )

    sys.exit(0)


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():

    clear_screen()

    show_banner()

    while True:

        show_menu()

        print()

        try:

            choice = input(
                "  [>] Select module: "
            ).strip().lower()

        except KeyboardInterrupt:

            exit_application()

        # ----------------------------------------------------
        # USERNAME INTELLIGENCE
        # ----------------------------------------------------

        if choice in (
            "1",
            "01"
        ):

            run_module(
                run_username_intelligence,
                "USERNAME INTELLIGENCE"
            )

        # ----------------------------------------------------
        # EMAIL INTELLIGENCE
        # ----------------------------------------------------

        elif choice in (
            "2",
            "02"
        ):

            run_module(
                run_email_intelligence,
                "EMAIL INTELLIGENCE"
            )

        # ----------------------------------------------------
        # DOMAIN INTELLIGENCE
        # ----------------------------------------------------

        elif choice in (
            "3",
            "03"
        ):

            run_module(
                run_domain_intelligence,
                "DOMAIN INTELLIGENCE"
            )

        # ----------------------------------------------------
        # IP INTELLIGENCE
        # ----------------------------------------------------

        elif choice in (
            "4",
            "04"
        ):

            run_module(
                run_ip_intelligence,
                "IP INTELLIGENCE"
            )

        # ----------------------------------------------------
        # WEBSITE RECONNAISSANCE
        # ----------------------------------------------------

        elif choice in (
            "5",
            "05"
        ):

            run_module(
                run_website_reconnaissance,
                "WEBSITE RECONNAISSANCE"
            )

        # ----------------------------------------------------
        # IMAGE INTELLIGENCE
        # ----------------------------------------------------

        elif choice in (
            "6",
            "06"
        ):

            run_module(
                run_image_intelligence,
                "IMAGE INTELLIGENCE"
            )

        # ----------------------------------------------------
        # FILE METADATA
        # ----------------------------------------------------

        elif choice in (
            "7",
            "07"
        ):

            run_module(
                run_file_metadata,
                "FILE METADATA ANALYSIS"
            )

        # ----------------------------------------------------
        # PHONE INTELLIGENCE
        # ----------------------------------------------------

        elif choice in (
            "8",
            "08"
        ):

            run_module(
                run_phone_intelligence,
                "PHONE NUMBER INTELLIGENCE"
            )

        # ----------------------------------------------------
        # URL ANALYSIS
        # ----------------------------------------------------

        elif choice in (
            "9",
            "09"
        ):

            run_module(
                run_url_analysis,
                "URL ANALYSIS"
            )

        # ----------------------------------------------------
        # NAME-BASED USERNAME DISCOVERY
        # ----------------------------------------------------

        elif choice == "10":

            run_module(
                run_name_username_discovery,
                "NAME → USERNAME DISCOVERY"
            )

        # ----------------------------------------------------
        # HELP
        # ----------------------------------------------------

        elif choice in (
            "h",
            "help",
            "?"
        ):

            show_help()

            pause()

            clear_screen()

            show_banner()

        # ----------------------------------------------------
        # CLEAR
        # ----------------------------------------------------

        elif choice in (
            "c",
            "clear"
        ):

            clear_screen()

            show_banner()

        # ----------------------------------------------------
        # EXIT
        # ----------------------------------------------------

        elif choice in (
            "0",
            "exit",
            "quit",
            "q"
        ):

            exit_application()

        # ----------------------------------------------------
        # INVALID INPUT
        # ----------------------------------------------------

        else:

            print()

            status_message(
                "[!]",
                "Invalid module selection."
            )

            print(
                "    Enter H for help."
            )

            pause()

            clear_screen()

            show_banner()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()