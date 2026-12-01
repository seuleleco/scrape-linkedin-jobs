#!/usr/bin/env python3
import sys
import json
import re
import time
import random
import argparse
from typing import List, Dict, Optional

import requests


# LinkedIn jobs search base URL
BASE_URL = "https://www.linkedin.com/jobs/search"

# Maps the --periodo option to LinkedIn's f_TPR (seconds ago) filter
PERIODOS = {
    "qualquer": "",
    "24h": "r86400",
    "7d": "r604800",
    "30d": "r2592000",
}


def extract_jobs_from_ldjson(html: str) -> List[Dict]:
    """Extract job listings from JSON-LD script tag in the page HTML."""
    jobs = []

    # Find the JSON-LD script tag
    match = re.search(
        r'<script type="application/ld\+json">(.*?)</script>',
        html,
        re.DOTALL,
    )
    if not match:
        return jobs

    ld_json_str = match.group(1)

    try:
        data = json.loads(ld_json_str)
    except json.JSONDecodeError:
        return jobs

    items = data.get("itemListElement", [])
    for item in items:
        try:
            url = item.get("url", "")
            # Clean up URL - remove tracking parameters
            url = clean_linkedin_url(url)

            title = item.get("name", "")
            # disambiguatingDescription is the company name; description is location
            company = item.get("disambiguatingDescription", "")
            location = item.get("description", "")

            # Extract job ID from URL
            job_id = extract_job_id(url)

            # Only add if we have minimum required data
            if title and job_id:
                jobs.append(
                    {
                        "url": url,
                        "titulo": title,
                        "empresa": company or "",
                        "localizacao": location or "",
                        "data_publicacao": None,
                        "id_vaga": job_id,
                    }
                )
        except (KeyError, TypeError):
            continue

    return jobs


def clean_linkedin_url(url: str) -> str:
    """Remove LinkedIn tracking parameters from the job URL."""
    if not url:
        return url
    # Remove refId, trackingId, position, pageNum parameters
    # Pattern: ?refId=...&trackingId=...&position=...&pageNum=...
    url = re.sub(r"[?&]refId=[^&]*", "", url)
    url = re.sub(r"[&]trackingId=[^&]*", "", url)
    url = re.sub(r"[&]position=[^&]*", "", url)
    url = re.sub(r"[&]pageNum=[^&]*", "", url)
    url = re.sub(r"[?&]$", "", url)  # Remove trailing ? or &
    return url


def extract_job_id(url: str) -> Optional[str]:
    """Extract the job ID from a LinkedIn job URL."""
    if not url:
        return None
    # Decode URL first to handle %23, etc., then extract ID
    from urllib.parse import unquote
    decoded = unquote(url)
    # Pattern: /jobs/view/<id> where ID may contain company name and number
    match = re.search(r"/jobs/view/([^/]+)$", decoded)
    if match:
        return match.group(1).rstrip("-")
    # Fallback: try to extract any ID from the path
    match = re.search(r"view/([^/]+)", decoded)
    if match:
        return match.group(1).rstrip("-")
    return None


def search_jobs(
    keywords: str,
    location: str = "",
    max_resultados: int = 50,
    delay: float = 3.0,
    periodo: str = "qualquer",
) -> List[Dict]:
    """
    Search for jobs on LinkedIn given keywords and location.

    Returns a list of job dictionaries with minimal metadata.
    """
    params = {
        "keywords": keywords,
        "location": location,
        "f_TPR": PERIODOS[periodo],  # Recent postings filter (empty = all)
        "f_WT": "2",  # Full-time jobs (2 = full-time)
        "f_AL": "",   # Affirmative labor filter
    }

    all_jobs = []
    seen_ids = set()

    # We'll fetch up to 3 pages (0, 1, 2) each with ~60 jobs
    # but stop early if we have enough or if results repeat
    for page in range(3):
        params["pageNum"] = str(page)

        try:
            resp = requests.get(
                BASE_URL,
                params=params,
                headers={
                    "User-Agent": (
                        "Mozilla/5.0 (X11; Linux x86_64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/120.0.0.0 Safari/537.36"
                    )
                },
                timeout=15,
            )
            if resp.status_code != 200:
                print(
                    f"Warning: Got status {resp.status_code} for page {page}",
                    file=sys.stderr,
                )
                break

            jobs = extract_jobs_from_ldjson(resp.text)

            if not jobs:
                # No more jobs found, stop paginating
                break

            # Deduplicate by job ID
            new_jobs = []
            for job in jobs:
                jid = job.get("id_vaga", "")
                if jid and jid not in seen_ids:
                    seen_ids.add(jid)
                    new_jobs.append(job)

            all_jobs.extend(new_jobs)

            # Stop if we have enough results
            if len(all_jobs) >= max_resultados:
                all_jobs = all_jobs[:max_resultados]
                break

            # Rate limit with random delay
            time.sleep(delay + random.uniform(1.0, 2.0))

        except requests.RequestException as e:
            print(f"Error fetching page {page}: {e}", file=sys.stderr)
            break

    return all_jobs


def main():
    parser = argparse.ArgumentParser(
        description="Search LinkedIn jobs and output results as JSON"
    )
    parser.add_argument(
        "keywords",
        help="Job search keywords (e.g., 'software engineer', 'python developer')",
    )
    parser.add_argument(
        "location",
        nargs="?",
        default="",
        help="Location filter (e.g., 'São Paulo', 'Remote', 'New York')",
    )
    parser.add_argument(
        "--max",
        "-n",
        type=int,
        default=50,
        help="Maximum number of results to return (default: 50)",
    )
    parser.add_argument(
        "--delay",
        "-d",
        type=float,
        default=3.0,
        help="Base delay in seconds between requests (default: 3.0)",
    )
    parser.add_argument(
        "--periodo",
        "-p",
        choices=list(PERIODOS),
        default="qualquer",
        help="Date filter: qualquer, 24h, 7d, 30d (default: qualquer)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output file path (defaults to stdout)",
    )

    args = parser.parse_args()

    print(
        f"Searching LinkedIn for: '{args.keywords}'"
        + (f" in '{args.location}'" if args.location else ""),
        file=sys.stderr,
    )
    print(f"Max results: {args.max}", file=sys.stderr)

    jobs = search_jobs(
        keywords=args.keywords,
        location=args.location,
        max_resultados=args.max,
        delay=args.delay,
        periodo=args.periodo,
    )

    # Format output
    output = [job for job in jobs]

    # Print JSON
    json_output = json.dumps(output, ensure_ascii=False, indent=2)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(json_output)
        print(
            f"Saved {len(output)} jobs to {args.output}",
            file=sys.stderr,
        )
    else:
        print(json_output)


if __name__ == "__main__":
    main()