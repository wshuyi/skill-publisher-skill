#!/usr/bin/env python3
"""
Privacy Checker for Claude Code Skills.

Scans skill files for potential privacy leaks before publishing.

Usage:
    python check_privacy.py /path/to/skill [--fix]

Checks for:
- API keys and tokens
- OAuth tokens
- Personal file paths (/Users/username/)
- Email addresses
- Hardcoded passwords
- AWS/GCP/Azure credentials
"""

import argparse
import os
import re
import sys
from pathlib import Path
from typing import NamedTuple


class Finding(NamedTuple):
    file: str
    line_num: int
    line: str
    issue_type: str
    severity: str  # "high", "medium", "low"


# Patterns to check
PATTERNS = {
    # High severity - definite secrets
    "api_key": {
        "pattern": r'(?:api[_-]?key|apikey)\s*[=:]\s*["\']?[\w-]{20,}',
        "severity": "high",
        "description": "API Key detected"
    },
    "oauth_token": {
        "pattern": r'oauth[_-]?token\s*[=:]\s*["\']?[\w-]{20,}',
        "severity": "high",
        "description": "OAuth Token detected"
    },
    "bearer_token": {
        "pattern": r'[Bb]earer\s+[\w-]{20,}',
        "severity": "high",
        "description": "Bearer Token detected"
    },
    "aws_key": {
        "pattern": r'AKIA[0-9A-Z]{16}',
        "severity": "high",
        "description": "AWS Access Key detected"
    },
    "private_key": {
        "pattern": r'-----BEGIN\s+(RSA\s+)?PRIVATE\s+KEY-----',
        "severity": "high",
        "description": "Private Key detected"
    },
    "github_token": {
        "pattern": r'ghp_[a-zA-Z0-9]{36}|gho_[a-zA-Z0-9]{36}|github_pat_[a-zA-Z0-9]{22}_[a-zA-Z0-9]{59}',
        "severity": "high",
        "description": "GitHub Token detected"
    },
    "generic_secret": {
        "pattern": r'(?:secret|password|passwd|pwd)\s*[=:]\s*["\'][^"\']{8,}["\']',
        "severity": "high",
        "description": "Hardcoded secret/password detected"
    },

    # Medium severity - potential PII
    "personal_path_macos": {
        "pattern": r'/Users/[a-zA-Z][a-zA-Z0-9_-]+/',
        "severity": "medium",
        "description": "Personal macOS path detected (should use ~/)"
    },
    "personal_path_linux": {
        "pattern": r'/home/[a-zA-Z][a-zA-Z0-9_-]+/',
        "severity": "medium",
        "description": "Personal Linux path detected (should use ~/)"
    },
    "personal_path_windows": {
        "pattern": r'C:\\Users\\[a-zA-Z][a-zA-Z0-9_-]+\\',
        "severity": "medium",
        "description": "Personal Windows path detected"
    },
    "email": {
        "pattern": r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        "severity": "low",
        "description": "Email address detected (verify if intentional)"
    },

    # Low severity - worth reviewing
    "ip_address": {
        "pattern": r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b',
        "severity": "low",
        "description": "IP address detected (verify if intentional)"
    },
    "localhost_port": {
        "pattern": r'localhost:\d{4,5}',
        "severity": "low",
        "description": "Localhost with port detected"
    },
}

# Files/patterns to skip
SKIP_PATTERNS = [
    r'\.git/',
    r'__pycache__/',
    r'\.pyc$',
    r'node_modules/',
    r'\.venv/',
    r'venv/',
    r'\.DS_Store',
]

# File extensions to check
CHECK_EXTENSIONS = {
    '.md', '.py', '.js', '.ts', '.json', '.yaml', '.yml',
    '.toml', '.ini', '.cfg', '.conf', '.sh', '.bash',
    '.env', '.txt', '.html', '.css',
}


def should_skip(path: str) -> bool:
    """Check if path should be skipped."""
    for pattern in SKIP_PATTERNS:
        if re.search(pattern, path):
            return True
    return False


def should_check_file(path: str) -> bool:
    """Check if file should be scanned."""
    ext = Path(path).suffix.lower()
    # Check files with known extensions or no extension (scripts)
    return ext in CHECK_EXTENSIONS or ext == ''


def scan_file(filepath: str) -> list[Finding]:
    """Scan a single file for privacy issues."""
    findings = []

    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Warning: Could not read {filepath}: {e}", file=sys.stderr)
        return findings

    for line_num, line in enumerate(lines, 1):
        for name, config in PATTERNS.items():
            if re.search(config["pattern"], line, re.IGNORECASE):
                # Skip if it looks like a placeholder
                if re.search(r'xxx|your[_-]|example|placeholder|\{.*\}|<.*>', line, re.IGNORECASE):
                    continue

                findings.append(Finding(
                    file=filepath,
                    line_num=line_num,
                    line=line.strip()[:100],  # Truncate long lines
                    issue_type=config["description"],
                    severity=config["severity"]
                ))

    return findings


def scan_directory(path: str) -> list[Finding]:
    """Recursively scan directory for privacy issues."""
    findings = []

    for root, dirs, files in os.walk(path):
        # Skip certain directories
        dirs[:] = [d for d in dirs if not should_skip(os.path.join(root, d))]

        for file in files:
            filepath = os.path.join(root, file)

            if should_skip(filepath):
                continue

            if not should_check_file(filepath):
                continue

            findings.extend(scan_file(filepath))

    return findings


def print_findings(findings: list[Finding]) -> None:
    """Print findings in a readable format."""
    if not findings:
        print("✅ No privacy issues detected!")
        return

    # Group by severity
    high = [f for f in findings if f.severity == "high"]
    medium = [f for f in findings if f.severity == "medium"]
    low = [f for f in findings if f.severity == "low"]

    print(f"\n⚠️  Found {len(findings)} potential privacy issues:\n")

    if high:
        print("🔴 HIGH SEVERITY (must fix before publishing):")
        print("-" * 60)
        for f in high:
            print(f"  {f.file}:{f.line_num}")
            print(f"    Issue: {f.issue_type}")
            print(f"    Line:  {f.line}")
            print()

    if medium:
        print("🟡 MEDIUM SEVERITY (should fix):")
        print("-" * 60)
        for f in medium:
            print(f"  {f.file}:{f.line_num}")
            print(f"    Issue: {f.issue_type}")
            print(f"    Line:  {f.line}")
            print()

    if low:
        print("🟢 LOW SEVERITY (review recommended):")
        print("-" * 60)
        for f in low:
            print(f"  {f.file}:{f.line_num}")
            print(f"    Issue: {f.issue_type}")
            print(f"    Line:  {f.line}")
            print()

    # Summary
    print("=" * 60)
    print(f"Summary: {len(high)} high, {len(medium)} medium, {len(low)} low")

    if high:
        print("\n❌ DO NOT PUBLISH until high severity issues are resolved!")
        sys.exit(1)
    elif medium:
        print("\n⚠️  Consider fixing medium severity issues before publishing.")
    else:
        print("\n✅ Safe to publish (low severity items are informational).")


def main():
    parser = argparse.ArgumentParser(
        description='Check skill files for privacy issues before publishing'
    )
    parser.add_argument('path', help='Path to skill directory')
    parser.add_argument('--fix', action='store_true',
                       help='Attempt to auto-fix issues (not yet implemented)')

    args = parser.parse_args()

    if not os.path.exists(args.path):
        print(f"Error: Path not found: {args.path}", file=sys.stderr)
        sys.exit(1)

    print(f"🔍 Scanning: {args.path}\n")

    if os.path.isfile(args.path):
        findings = scan_file(args.path)
    else:
        findings = scan_directory(args.path)

    print_findings(findings)


if __name__ == '__main__':
    main()
