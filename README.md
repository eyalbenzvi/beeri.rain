<div dir="rtl">

# גשם בבארי

אתר מדידות הגשמים של קיבוץ בארי, מעונת 1946/47 ועד היום.
האתר מתפרסם ב-GitHub Pages כקובץ HTML יחיד וסגור (`index.html` בשורש ה-branch `main`): הפונטים, הסמל והנתונים מוטמעים בו, והוא לא טוען שום דבר מהרשת.

כתובת האתר: https://eyalbenzvi.github.io/beeri.rain/

## מבנה

| נתיב | מה יש בו |
| --- | --- |
| `src/index.src.html` | המקור היחיד לעריכה: HTML, CSS ו-JS |
| `data/rain-source.xlsx` | טבלת המדידות המקורית |
| `data/rain.json` | הנתונים שנגזרים מהטבלה |
| `assets/` | הפונטים (Fredoka, Assistant) וסמל הקיבוץ |
| `scripts/` | סקריפטי ההמרה והבנייה |
| `index.html` | הקובץ הבנוי שמתפרסם. **לא עורכים אותו ביד** |

## איך מעדכנים נתונים

1. מחליפים את `data/rain-source.xlsx` בגרסה המעודכנת.
2. מריצים:

   ```
   python3 scripts/xlsx_to_json.py && python3 scripts/build.py
   ```

   ההמרה דורשת `pip install openpyxl`, ועוצרת עם שגיאה אם סכום החודשים בשורה לא שווה לסך העונתי.
3. תא ריק בטבלה הוא "אין רישום", לא אפס.

## איך בונים

אחרי כל שינוי ב-`src/index.src.html`, בנתונים או ב-`assets/`:

```
python3 scripts/build.py
```

הבנייה משתמשת רק בספרייה הסטנדרטית של Python ויוצרת את `index.html` בשורש.

לפני commit פותחים את `index.html` בדפדפן ברוחב 390 וברוחב 1440, ומוודאים שאין שגיאות בקונסול ואין גלילה אופקית.
תמיד עושים commit גם למקור וגם ל-`index.html` הבנוי, כי Pages מפרסם את הקובץ הבנוי כמו שהוא.

כללי העבודה המלאים נמצאים ב-`CLAUDE.md`.

</div>
