# 🛡️ Shield OSINT

A modular command-line OSINT framework for gathering, analyzing, and organizing publicly available information.

Shield OSINT is part of the **Shield cybersecurity tools series** and provides multiple intelligence and analysis modules through a unified terminal interface.

> ⚠️ **Disclaimer:** Shield OSINT is intended for educational purposes, security research, and lawful investigations involving publicly available information. Users are responsible for complying with applicable laws, privacy requirements, and platform terms of service.

---

## ✨ Features

### 🔎 Intelligence

- Username Intelligence
- Email Intelligence
- Domain Intelligence
- IP Intelligence
- Website Reconnaissance

### 🔬 Analysis

- Image Intelligence
- File Metadata Analysis
- Phone Number Intelligence
- URL Analysis

### 🧩 Discovery

- Name-Based Username Discovery
- Username variation generation
- Public profile endpoint checks

### ⚙️ Framework

- Clean command-line interface
- Modular architecture
- Structured results
- JSON report generation
- Cross-platform Python support
- Expandable module system

---

## 🖥️ Preview

```text
 ███████╗██╗  ██╗██╗███████╗██╗     ██████╗
 ██╔════╝██║  ██║██║██╔════╝██║     ██╔══██╗
 ███████╗███████║██║█████╗  ██║     ██║  ██║
 ╚════██║██╔══██║██║██╔══╝  ██║     ██║  ██║
 ███████║██║  ██║██║███████╗███████╗██████╔╝
 ╚══════╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝╚═════╝

        O P E N - S O U R C E   I N T E L L I G E N C E

                     VERSION 1.0.0


┌─[ INTELLIGENCE ]──────────────────────────────────────────────┐
│                                                              │
│  [01] Username Intelligence                                  │
│  [02] Email Intelligence                                     │
│  [03] Domain Intelligence                                    │
│  [04] IP Intelligence                                        │
│  [05] Website Reconnaissance                                 │
│                                                              │
└──────────────────────────────────────────────────────────────┘

┌─[ ANALYSIS ]──────────────────────────────────────────────────┐
│                                                              │
│  [06] Image Intelligence                                     │
│  [07] File Metadata Analysis                                 │
│  [08] Phone Number Intelligence                              │
│  [09] URL Analysis                                           │
│                                                              │
└──────────────────────────────────────────────────────────────┘

┌─[ DISCOVERY ]─────────────────────────────────────────────────┐
│                                                              │
│  [10] Name → Username Discovery                              │
│                                                              │
└──────────────────────────────────────────────────────────────┘

  [>] Select module:
```

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/dmsharmacr7-allrounder/Shield-OSINT.git
```

### 2. Navigate to the project directory

```bash
cd Shield-OSINT
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

If the project requires API keys, copy `.env.example`:

```text
.env.example → .env
```

Then add your API keys to the `.env` file.

Example:

```env
SERPAPI_KEY=your_api_key_here
```

> Never upload your `.env` file or API keys to GitHub.

### 5. Run Shield OSINT

```bash
python main.py
```

---

# 🧩 Modules

## [01] Username Intelligence

Checks supported public profile endpoints for an exact username.

Results may include supported platforms such as:

- GitHub
- Reddit
- Instagram
- Steam
- LinkedIn
- Facebook
- X
- YouTube
- TikTok
- Twitch
- Pinterest

> A detected username does not prove the identity of the account owner.

---

## [02] Email Intelligence

Analyzes an email address and gathers available information related to its domain.

---

## [03] Domain Intelligence

Collects publicly available domain information, which may include:

- DNS records
- Domain configuration
- WHOIS information
- Related technical details

---

## [04] IP Intelligence

Analyzes publicly available information associated with an IP address.

---

## [05] Website Reconnaissance

Collects publicly accessible information from a website for analysis.

---

## [06] Image Intelligence

Analyzes an image and extracts available information, including:

- File information
- Image metadata
- EXIF data when available
- Image hashes

Some configurations may also support image-based web search through external APIs.

---

## [07] File Metadata Analysis

Extracts available metadata and technical information from supported files.

---

## [08] Phone Number Intelligence

Analyzes phone number formatting and available numbering metadata.

---

## [09] URL Analysis

Analyzes URLs and may inspect:

- URL structure
- Hostname
- DNS resolution
- HTTP response information
- Redirects
- Selected HTTP headers
- TLS/SSL information

---

## [10] Name-Based Username Discovery

Generates possible username variations based on information such as:

- Name
- Nickname
- Optional birth year

Generated candidates can then be checked against supported public profile endpoints.

> **Important:** A username match is only a possible match. It does not prove that an account belongs to a specific person.

---

## 📁 Project Structure

```text
Shield-OSINT/
│
├── main.py
├── config.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
│
├── modules/
│   ├── __init__.py
│   ├── username_intelligence.py
│   ├── email_intelligence.py
│   ├── domain_intelligence.py
│   ├── ip_intelligence.py
│   ├── website_reconnaissance.py
│   ├── image_intelligence.py
│   ├── file_metadata.py
│   ├── phone_intelligence.py
│   ├── url_analysis.py
│   └── name_username_discovery.py
│
└── reports/
    └── .gitkeep
```

---

## ⚠️ Responsible Use

Shield OSINT should only be used for:

- Educational purposes
- Security research
- Your own accounts and systems
- Authorized investigations
- Publicly available information
- CTF and training environments
- Security testing with appropriate permission

Users are responsible for ensuring that their use of the tool complies with applicable laws, privacy regulations, and platform terms.

The developer is not responsible for misuse of this software.

---

## 🗺️ Roadmap

Future development ideas:

- [ ] Improved terminal interface
- [ ] HTML report generation
- [ ] Improved JSON reporting
- [ ] Additional public data sources
- [ ] More username platforms
- [ ] Candidate ranking for username discovery
- [ ] Investigation workspaces
- [ ] Scan history
- [ ] Cross-module result correlation
- [ ] Plugin architecture
- [ ] Configuration profiles
- [ ] Improved error handling

---

## 🤝 Contributing

Contributions, bug reports, feature suggestions, and improvements are welcome.

### How to contribute

1. Fork the repository.
2. Create a new branch:

```bash
git checkout -b feature/your-feature-name
```

3. Make your changes.
4. Commit your changes:

```bash
git commit -m "Add your feature"
```

5. Push your branch:

```bash
git push origin feature/your-feature-name
```

6. Open a Pull Request.

---

# 🛡️ Shield Cybersecurity Series

Shield OSINT is part of the **Shield cybersecurity tools series**.

### Projects

- 🕵️ **Shield OSINT** — A modular framework for gathering and analyzing publicly available information.
- 🛡️ **Shield Vulnerability Scanner** — A modular security assessment and vulnerability scanning tool.
- 🔐 More Shield security tools planned for the future.

---

## 📜 License

This project is licensed under the terms described in the included `LICENSE` file.

---

## 👨‍💻 Author

Developed by **DM Sharma**

---

## ⭐ Support

If you find **Shield OSINT** useful or interesting, consider giving the repository a **star ⭐**.

It helps the project reach more developers, cybersecurity learners, and security researchers.
