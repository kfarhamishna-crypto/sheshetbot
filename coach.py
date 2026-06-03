#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
oshri-coach — מאמן יומי אישי.

מה הסקריפט עושה (זרימה):
  1. קורא את projects.json (רשימת הפרויקטים, סטטוס, צעד הבא, חסמים).
  2. שולח את המידע ל-Anthropic API ומבקש הודעת בוקר קצרה וממוקדת.
  3. שולח את ההודעה שחזרה לטלגרם דרך Bot API.

המפתחות והטוקנים נקראים ממשתני סביבה (Secrets ב-GitHub Actions):
  ANTHROPIC_API_KEY  — מפתח מ-console.anthropic.com
  TELEGRAM_BOT_TOKEN — טוקן מ-BotFather
  TELEGRAM_CHAT_ID   — מזהה הצ'אט שאליו שולחים
אופציונלי:
  COACH_MODEL        — שם המודל (ברירת מחדל: claude-sonnet-4-6)
"""

import os
import sys
import json
import datetime
import urllib.request
import urllib.error

# ----- 1. קבועים והגדרות -----
# מודל ברירת מחדל: sonnet — איזון טוב בין איכות לעלות לקריאה יומית קצרה.
# רוצים זול יותר? הגדירו COACH_MODEL=claude-haiku-4-5-20251001
DEFAULT_MODEL = "claude-sonnet-4-6"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
PROJECTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "projects.json")


def load_projects(path):
    """קורא ומחזיר את תוכן projects.json כמילון פייתון."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_prompt(data):
    """בונה את הפרומפט לקלוד מתוך נתוני הפרויקטים."""
    today = datetime.date.today().strftime("%d/%m/%Y")
    owner = data.get("owner", "")
    # מרכיב טקסט קריא לכל פרויקט
    lines = []
    for p in data.get("projects", []):
        lines.append(
            f"- {p.get('name','')} | סטטוס: {p.get('status','')} | "
            f"עדיפות: {p.get('priority','')} | צעד הבא: {p.get('next_action','')}"
            + (f" | חסם: {p['blocker']}" if p.get("blocker") else "")
        )
    projects_text = "\n".join(lines)

    return (
        f"היום {today}. אתה מאמן אישי של {owner}.\n"
        f"להלן הפרויקטים הפעילים:\n{projects_text}\n\n"
        "כתוב הודעת בוקר קצרה (עד 6 שורות) בעברית:\n"
        "1. ברכת בוקר אנושית וקצרה.\n"
        "2. המלצה על פרויקט אחד ספציפי להתמקד בו היום (לפי עדיפות/חסם), והצעד הקונקרטי הראשון.\n"
        "3. משפט סיום מעודד אך לא מנופח.\n"
        "בלי אימוג'ים מוגזמים, בלי מילות התלהבות ריקות."
    )


def call_anthropic(api_key, model, prompt):
    """שולח את הפרומפט ל-Anthropic API ומחזיר את טקסט התשובה."""
    payload = json.dumps({
        "model": model,
        "max_tokens": 600,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")

    req = urllib.request.Request(
        ANTHROPIC_URL,
        data=payload,
        method="POST",
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    # התשובה היא רשימת בלוקי תוכן — מאחדים את הטקסט
    return "".join(block.get("text", "") for block in result.get("content", [])).strip()


def send_telegram(bot_token, chat_id, text):
    """שולח הודעת טקסט לטלגרם דרך Bot API."""
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": text,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    # ----- קריאת משתני הסביבה -----
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    model = os.environ.get("COACH_MODEL", DEFAULT_MODEL)

    # בדיקה שכל המפתחות קיימים — נכשל מוקדם עם הודעה ברורה
    missing = [k for k, v in {
        "ANTHROPIC_API_KEY": api_key,
        "TELEGRAM_BOT_TOKEN": bot_token,
        "TELEGRAM_CHAT_ID": chat_id,
    }.items() if not v]
    if missing:
        print("חסרים משתני סביבה: " + ", ".join(missing), file=sys.stderr)
        sys.exit(1)

    # ----- הזרימה הראשית -----
    data = load_projects(PROJECTS_FILE)
    prompt = build_prompt(data)
    print("שולח בקשה ל-Anthropic API...")
    message = call_anthropic(api_key, model, prompt)
    print("התקבלה הודעה:\n" + message)
    print("שולח לטלגרם...")
    send_telegram(bot_token, chat_id, message)
    print("נשלח בהצלחה.")


# urllib.parse נדרש ל-send_telegram — מיובא כאן כדי לשמור על סדר הקובץ
import urllib.parse  # noqa: E402

if __name__ == "__main__":
    main()
