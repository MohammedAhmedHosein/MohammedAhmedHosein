#!/usr/bin/env python3
"""
Show a featured project in README.md only while its repository is public.

Each featured project has a file featured/<owner>__<repo>.md and a block in README.md:
  <!-- FEATURED owner/repo ... -->  ...content...  <!-- /FEATURED -->
The block is filled from the file while the repository is public, and emptied (markers kept)
when it is private or gone. Visibility is checked without a token, exactly as a visitor sees it.
"""
import json, pathlib, re, sys, urllib.error, urllib.request


def is_public(repo):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}", headers={"User-Agent": "featured-projects"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return not json.load(r).get("private", False)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def main():
    readme = pathlib.Path("README.md")
    text = readme.read_text()
    block = re.compile(r"(<!-- FEATURED (\S+)[^\n]*-->\n)(.*?)(<!-- /FEATURED -->)", re.S)

    def fill(m):
        head, repo, _, tail = m.groups()
        source = pathlib.Path("featured") / (repo.replace("/", "__") + ".md")
        try:
            visible = is_public(repo)
        except Exception as e:  # cannot tell: leave the block as it is
            print(f"warn: could not check {repo}: {e}", file=sys.stderr)
            return m.group(0)
        if visible and source.exists():
            print(f"show {repo}")
            return head + source.read_text().rstrip("\n") + "\n" + tail
        print(f"hide {repo}: not public")
        return head + tail

    updated = block.sub(fill, text)
    if updated != text:
        readme.write_text(updated)


if __name__ == "__main__":
    main()
