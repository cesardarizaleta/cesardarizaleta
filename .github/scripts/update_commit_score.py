"""Refresh the arcade scoreboard with this year's indexed public GitHub commits."""
import os
from datetime import date
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json


ROOT = Path(__file__).resolve().parents[2]
SCOREBOARD = ROOT / 'assets' / '06-commit-score.svg'
OWNER = 'cesardarizaleta'


def fetch_count(year):
    query = urlencode({'q': f'author:{OWNER} author-date:>={year}-01-01 is:public', 'per_page': 1})
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'cesar-arcade-readme'}
    token = os.environ.get('ARCADE_GITHUB_TOKEN')
    if token:
        headers['Authorization'] = f'Bearer {token}'
    request = Request(f'https://api.github.com/search/commits?{query}', headers=headers)
    with urlopen(request, timeout=20) as response:
        data = json.load(response)

    count = data.get('total_count')
    if data.get('incomplete_results') is not False or type(count) is not int or count < 0:
        raise ValueError('GitHub did not return a complete commit count')
    return count


def scoreboard_svg(count, year):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="139" viewBox="0 0 900 139" role="img" aria-labelledby="title desc">
  <title id="title">{count} public commits in {year}</title>
  <desc id="desc">Commits by cesardarizaleta indexed by GitHub on default branches in public repositories.</desc>
  <defs>
    <pattern id="lines" width="8" height="8" patternUnits="userSpaceOnUse">
      <rect width="8" height="8" fill="#190e32"/>
      <path d="M0 7h8" stroke="#20103c"/>
    </pattern>
  </defs>
  <path d="M14 2h872l12 12v111l-12 12H14L2 125V14Z" fill="url(#lines)" stroke="#67ecff" stroke-width="2"/>
  <path d="M30 42h60l9 9v44l-9 9H30l-9-9V51Z" fill="#21123d" stroke="#623296" stroke-width="2"/>
  <path d="M36 74h12l7-14 11 26 8-12h11" fill="none" stroke="#67ecff" stroke-width="4"/>
  <g font-family="monospace" font-weight="700">
    <text x="121" y="40" fill="#67ecff" font-size="17" letter-spacing="2">COMMIT SCORE / {year}</text>
    <text x="121" y="79" fill="#fff2ff" font-size="24">PUBLIC COMMITS</text>
    <text x="121" y="107" fill="#cdb9e8" font-size="17">GITHUB · DEFAULT BRANCHES</text>
    <text x="867" y="69" text-anchor="end" fill="#9e267f" font-size="62">{count}</text>
    <text x="862" y="64" text-anchor="end" fill="#cdff48" font-size="62">{count}</text>
    <text x="864" y="100" text-anchor="end" fill="#ff59ca" font-size="14" letter-spacing="1">GITHUB SEARCH SCORE</text>
  </g>
  <path d="M861 114h-10m-8 0h-10m-8 0h-10m-8 0h-10" stroke="#67ecff" stroke-width="3"/>
</svg>
'''


def main():
    year = date.today().year
    count = fetch_count(year)
    image = scoreboard_svg(count, year)
    if not SCOREBOARD.exists() or SCOREBOARD.read_text(encoding='utf-8') != image:
        SCOREBOARD.write_text(image, encoding='utf-8')
    print(f'{count} public commits in {year}')


if __name__ == '__main__':
    main()
