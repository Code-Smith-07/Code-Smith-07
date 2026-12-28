"""Writes README.md with picture links pinned to a commit. Run: python3 tools/make_readme.py <commit id>"""
import os
import sys

BASE = f"https://cdn.jsdelivr.net/gh/Code-Smith-07/Code-Smith-07@{sys.argv[1]}/assets/"
STORE, REPO = "https://apps.apple.com/us/app/", "https://github.com/Code-Smith-07/"
APPS = [("diary", "daily-diary-notes/id6795324786", "Daily Diary Notes: a private diary that behaves like a real book"),
        ("codequest", "code-quest-pro/id6816425215", "Code Quest Pro: learn C, C++ and Python and run code offline"),
        ("capture", "3d-capture-pro/id6823909099", "3D Capture Pro: turns photos of real objects into 3D models"),
        ("control", "control-pro-desktop-remote/id6792541452", "Control Pro: a trackpad, keyboard and live screen for your Mac"),
        ("birthdays", "birthdays-reminder-pro/id6754542389", "Birthdays Reminder Pro: countdowns and reminders for every birthday"),
        ("prompt", "prompt-notes-pro/id6761737451?mt=12", "Prompt Notes Pro for Mac: keeps your AI prompts and code snippets ready"),
        ("fur", "fur-explorer/id6829046329?mt=12", "Fur Explorer for Mac: browse files on a shelf, not in a folder tree"),
        ("studio", "3d-capture-pro-studio/id6823922269?mt=12", "3D Capture Pro Studio for Mac: builds the 3D models right on your Mac")]
CODE = [("immigration", "ImmigrationOS", "ImmigrationOS: checks visa eligibility in a chat, with a local AI"), ("consensus", "Consensus", "Consensus: humans and AI discuss, then vote as a group"),
        ("offline", "offline-ai-macos", "Offline AI for macOS: runs AI models on your Mac, without the cloud"), ("jyotish", "Jyotish-Vedic", "Jyotish Vedic: Kundli, Dasha and Panchang worked out in the browser")]
LINKS = [("website", "https://officialvishwateja.com", "Website"), ("store", "https://apps.apple.com/us/developer/official-vishwateja/id1848761157", "App Store"),
         ("email", "mailto:officialvishwateja@proton.me", "Email")]


def wide(name, small, alt, url=None):
    s = f'<picture>\n  <source media="(max-width: 640px)" srcset="{BASE}{small}.svg">\n  <img src="{BASE}{name}.svg" width="100%" alt="{alt}">\n</picture>'
    return '<p align="center">\n' + (f'<a href="{url}">{s}</a>' if url else s) + "\n</p>\n\n"


def row(prefix, items, width, root=""):
    return '<p align="center">\n' + "\n".join(f'<a href="{root}{u}"><img src="{BASE}{prefix}{f}.svg" width="{width}" alt="{a}"></a>' for f, u, a in items) + "\n</p>\n\n"


r = wide("hero", "hero-mobile", "Vishwateja S B. Software Developer and AI Data Analyst. 9 apps on the App Store. One operating system from scratch.")
r += wide("stats", "stats-mobile", "9 App Store apps, 3 of them for Mac, 1 operating system from scratch, 12+ public repos")
r += '<h2 align="center">On the App Store</h2>\n\n'
r += wide("app-notesx-wide", "app-notesx", "Notes X: handwritten notes, 3D sketches, flashcards and grid paper", STORE + "notes-x-handwritten-notes/id6837386472")
r += row("app-", APPS, 400, STORE)
r += '<h2 align="center">Open source</h2>\n\n'
r += wide("orangeos", "orangeos-mobile", "Orange OS: an operating system written from scratch in Zig", REPO + "OrangeOS")
r += row("code-", CODE, 400, REPO)
r += '<h2 align="center">Toolbox</h2>\n\n'
r += wide("toolbox", "toolbox-mobile", "Swift, SwiftUI, Metal, Zig, C, Python, TypeScript, React, FastAPI, PostgreSQL, MySQL, Docker, Firebase and Git")
r += row("link-", LINKS, 230)
r += '<p align="center">© 2026 Official Vishwateja. All Rights Reserved.</p>\n'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "README.md"), "w", encoding="utf-8").write(r)
