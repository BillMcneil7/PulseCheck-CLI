import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

if os.name == "nt":
    os.system("")

# Замените 'your-org' на название вашей организации/аккаунта на GitHub
PROJECTS = {
    "1": ("PulseCheck CLI", "your-org/pulse-check-cli"),
    "2": ("PortSentry CLI", "your-org/portsentry-cli"),
    "3": ("CryoSnap Vault", "your-org/cryosnap-cli"),
}

class Color:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    DIM = "\033[2m"

def fetch_release_metadata(repo: str, tag: str | None = None, token: str | None = None) -> dict:
    endpoint = (
        f"https://github.com{repo}/releases/tags/{tag}"
        if tag
        else f"https://github.com{repo}/releases/latest"
    )
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Release-Installer/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = Request(endpoint, headers=headers)
    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except HTTPError as exc:
        print(f"{Color.RED}✖ GitHub API error ({exc.code}): {exc.reason}{Color.RESET}", file=sys.stderr)
        sys.exit(1)
    except URLError as exc:
        print(f"{Color.RED}✖ Network error: {exc.reason}{Color.RESET}", file=sys.stderr)
        sys.exit(1)

def download_file(url: str, dest_path: Path, token: str | None = None) -> None:
    headers = {"User-Agent": "Release-Installer/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = Request(url, headers=headers)
    with urlopen(req, timeout=60) as resp, open(dest_path, "wb") as out:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            out.write(chunk)

def sha256_sum(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def verify_checksums(download_dir: Path) -> bool:
    checksum_file = download_dir / "checksums.txt"
    if not checksum_file.exists():
        return True

    print(f"\n{Color.CYAN}🔍 Verifying SHA-256 checksums...{Color.RESET}")
    all_ok = True
    for line in checksum_file.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) < 2:
            continue
        expected_hash, filename = parts[0].lower(), parts[-1].lstrip("*")
        target = download_dir / filename
        if not target.exists():
            continue
        actual_hash = sha256_sum(target).lower()
        if actual_hash == expected_hash:
            print(f"  {Color.GREEN}✔ {filename}: OK{Color.RESET}")
        else:
            print(f"  {Color.RED}✖ {filename}: HASH MISMATCH!{Color.RESET}", file=sys.stderr)
            all_ok = False
    return all_ok

def install_assets(downloaded_files: list[Path], silent_msi: bool = True) -> None:
    if os.name != "nt":
        print(f"{Color.YELLOW}▲ Non-Windows OS detected: skipping .msi/.ps1 execution.{Color.RESET}")
        return

    print(f"\n{Color.CYAN}{Color.BOLD}⚙️  Installing downloaded packages...{Color.RESET}")
    for file_path in downloaded_files:
        ext = file_path.suffix.lower()
        if ext == ".msi":
            cmd = ["msiexec", "/i", str(file_path.resolve())]
            if silent_msi:
                cmd.extend(["/qn", "/norestart"])
            print(f"  → Running MSI installer: {file_path.name}")
            res = subprocess.run(cmd)
            if res.returncode == 0:
                print(f"  {Color.GREEN}✔ Installed {file_path.name}{Color.RESET}")
            else:
                print(
                    f"  {Color.RED}✖ MSI installer exited with code {res.returncode} "
                    f"(try running as Administrator).{Color.RESET}",
                    file=sys.stderr,
                )
        elif ext == ".ps1":
            cmd = [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(file_path.resolve()),
            ]
            print(f"  → Executing PowerShell script: {file_path.name}")
            res = subprocess.run(cmd)
            if res.returncode == 0:
                print(f"  {Color.GREEN}✔ Executed {file_path.name}{Color.RESET}")
            else:
                print(f"  {Color.RED}✖ Script exited with code {res.returncode}{Color.RESET}", file=sys.stderr)

def choose_repo_interactive() -> str:
    print(f"\n{Color.CYAN}{Color.BOLD}Select software to download & install:{Color.RESET}")
    for key, (title, repo) in PROJECTS.items():
        print(f"  [{key}] {title} ({repo})")
    choice = input("\nEnter number (1-3): ").strip()
    if choice in PROJECTS:
        return PROJECTS[choice][1]
    print(f"{Color.RED}Invalid selection.{Color.RESET}", file=sys.stderr)
    sys.exit(1)

def main() -> None:
    parser = argparse.ArgumentParser(description="Download and install all assets from a GitHub Release.")
    parser.add_argument("--repo", default=None, help="GitHub repository in 'owner/repo' format")
    parser.add_argument("--tag", default=None, help="Specific release tag (defaults to latest release)")
    parser.add_argument("--dir", type=Path, default=Path("./release_downloads"), help="Download folder")
    parser.add_argument("--token", default=os.getenv("GITHUB_TOKEN"), help="Optional GitHub token")
    parser.add_argument("--no-install", action="store_true", help="Only download and verify files without installing")
    parser.add_argument("--interactive-msi", action="store_true", help="Show MSI GUI wizard instead of silent install")
    args = parser.parse_args()

    repo = args.repo if args.repo else choose_repo_interactive()

    print(f"\n{Color.CYAN}{Color.BOLD}📦 Fetching release info for {repo}...{Color.RESET}")
    release = fetch_release_metadata(repo, tag=args.tag, token=args.token)
    tag_name = release.get("tag_name", "unknown")
    assets = release.get("assets", [])

    if not assets:
        print(f"{Color.YELLOW}▲ No downloadable assets found in release {tag_name}.{Color.RESET}")
        sys.exit(0)

    target_dir = args.dir / repo.split("/")[-1]
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"{Color.DIM}Release: {tag_name} | Assets found: {len(assets)} | Target: {target_dir.resolve()}{Color.RESET}\n")

    downloaded: list[Path] = []
    for asset in assets:
        name = asset["name"]
        url = asset["browser_download_url"]
        dest = target_dir / name
        print(f"  ⬇ Downloading {name}...", end=" ", flush=True)
        download_file(url, dest, token=args.token)
        print(f"{Color.GREEN}Done{Color.RESET}")
        downloaded.append(dest)

    if not verify_checksums(target_dir):
        print(f"{Color.RED}✖ Aborting installation due to checksum mismatch.{Color.RESET}", file=sys.stderr)
        sys.exit(1)

    if not args.no_install:
        install_assets(downloaded, silent_msi=not args.interactive_msi)

    print(f"\n{Color.GREEN}{Color.BOLD}✔ All tasks completed.{Color.RESET}\n")

if __name__ == "__main__":
    main()
