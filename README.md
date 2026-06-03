# oshri-coach

מאמן יומי אישי: כל בוקר ב-7:00 (שעון ישראל) הסקריפט קורא את `projects.json`,
מבקש מ-Claude הודעת בוקר ממוקדת על הפרויקטים, ושולח אותה לטלגרם.

## איך זה עובד
1. `coach.py` קורא את רשימת הפרויקטים מ-`projects.json`.
2. שולח אותה ל-Anthropic API ומבקש הודעת בוקר קצרה (פרויקט להתמקד בו + צעד ראשון).
3. שולח את ההודעה לטלגרם דרך Bot API.
4. `.github/workflows/daily.yml` מריץ את הכל ב-cron יומי (04:00 UTC = 07:00 קיץ / 06:00 חורף).

> הסקריפט משתמש רק בספריות הסטנדרטיות של פייתון (`urllib`) — אין צורך ב-`pip install`.

## הגדרת Secrets (חובה כדי שיעבוד)
ב-GitHub: **Settings → Secrets and variables → Actions → New repository secret**, להוסיף שלושה:

| Secret | מאיפה משיגים |
|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys |
| `TELEGRAM_BOT_TOKEN` | שולחים `/newbot` ל-[@BotFather](https://t.me/BotFather) ומקבלים טוקן |
| `TELEGRAM_CHAT_ID` | ראו למטה |

### איך משיגים את TELEGRAM_CHAT_ID
1. שולחים הודעה כלשהי לבוט שיצרתם (חיפוש לפי השם שנתתם ב-BotFather).
2. פותחים בדפדפן: `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates`
   (להחליף `<BOT_TOKEN>` בטוקן האמיתי).
3. מחפשים בתשובת ה-JSON את `"chat":{"id": ...}` — המספר הזה הוא ה-CHAT_ID.

## הרצה ידנית לבדיקה
לשונית **Actions** → workflow בשם **daily-coach** → **Run workflow**.

## הרצה מקומית
```powershell
$env:ANTHROPIC_API_KEY="..."; $env:TELEGRAM_BOT_TOKEN="..."; $env:TELEGRAM_CHAT_ID="..."
python coach.py
```

## שינוי מודל / עלות
ברירת מחדל: `claude-sonnet-4-6`. לזול יותר, להגדיר משתנה סביבה `COACH_MODEL=claude-haiku-4-5-20251001`.
