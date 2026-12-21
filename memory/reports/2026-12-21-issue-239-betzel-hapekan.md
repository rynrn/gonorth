# בצל הפקאן במושב קשת — פרסום ואימות, 21.12.2026

[כרטיס 239](https://github.com/rynrn/gonorth/issues/239) · [דף המקום שפורסם](https://gonorth.co.il/places/betzel-hapekan-keshet/)

## מחקר והכרעות

- בבדיקת כפילות נפרדת של המפיק והסוקר נמצאו 316 רשומות WordPress/GeoDirectory ייחודיות בכל הסטטוסים (187 פוסטים, 129 שורות GD ללא פוסט). נבדקו 113 רשומות place-facts, 172 כרטיסים, 56 PRs והרשימה המקומית והמרוחקת. הכרטיס הנוכחי ושורה 155 הם ההתאמות היחידות. עין קשתות ומערת קשת הן מקומות שונים.
- אתר העסק ועמוד היחידות החזירו 200 וזיהו שתי בקתות עץ, יחידת חרמון עד 6 וכנרת עד 9, חדר הורים נפרד, מטבחון, חצר, פינת אוכל משותפת, התאמות לשומרי שבת וחניה ללא תשלום. הזמנה ישירה בטלפון 052-818-9181 ובאתר. קיבולת מדריכי התיירות שונה (14 במתחם או 6 ליחידה), ולכן הערכים לכל יחידה מיוחסים לאתר העסק ומוצע לאמת הרכב ומיטות בעת הזמנה. [אתר העסק](https://bezelhapekan.co.il/), [יחידות](https://bezelhapekan.co.il/units), [תיירות גולן](https://dev.tourgolan.org.il/listing/betzalpekan/), [מדריך צימרים](https://www.zimmernorthisrael.co.il/listings/l1298-%D7%91%D7%A6%D7%9C_%D7%94%D7%A4%D7%A7%D7%90%D7%9F_%D7%A7%D7%A9%D7%AA.html)
- Google Places API New אומת בשרת: OPERATIONAL, Place ID `ChIJl9mPj-ipHhURiUjTv7SGMoQ`, נקודה 32.978569, 35.8092155, דירוג 4.9 מ־127 ביקורות וטלפון תואם. הדירוג נשמר כראיה בלבד. מקור העסק מפנה למושב קשת בלבד. מספר 12 מופיע ב־B144 אך לא אומת ככניסה. שעות הקשר במקורות שונות ומועדי כניסה/יציאה אינם מאומתים. לפי מסלול החלופה בכרטיס, הוצג סמן העסק במפה, ניתנו הוראות לתיאום כניסה וחניה עם המארחים, קישורי נהיגה הוסתרו ושדות רחוב ושעות מבניות נותרו ריקים. [Google Maps](https://maps.google.com/?cid=9525824272712550537), [B144](https://www.b144.co.il/b144_sip/401D0D1A4370655D4D15011742/), [איזי](https://easy.co.il/page/10017425)

כל המקורות נבדקו ב־21.12.2026. רשומה בעברית RTL, תקציר, כותרת ותיאור SEO והזמנה. שיוך לינה (`accommodation`, 18), אזור גולן (`golan`, 29). המחשה מקורית ב־ImageGen על סמך טקסט בלבד, WebP בגודל 1536×1024, עם ALT תיאורי, גילוי נאות בגוף ובכיתוב ותיאור השיתוף. תמונות Google לא הועתקו. [מדיניות Google Places](https://developers.google.com/maps/documentation/places/web-service/policies)

## ביצוע וביקורת

L2, באמצעות GeoDirectory REST ו־WordPress API תחת חשבון מאומת 6, Place Data API וממשק place-facts בלבד. רשומה 764 נוצרה ב־pending, מדיה 765 וגלריה 31 הוצמדו לאחר בדיקה. `tools/validate-place-records.py` החזיר 1 רשומה, 0 שגיאות, 0 אזהרות. סוכן listings כתב וסוכן content-quality עצמאי אישר את JSON, HTML וההמחשה המדויקים. [ביקורת תוכן](https://github.com/rynrn/gonorth/issues/239#issuecomment-7905628126), [ביקורת חוזרת קנונית](https://github.com/rynrn/gonorth/issues/239#issuecomment-7905695994)

סוכן האיכות בדק עצמאית 38 שדות, 2 קואורדינטות ו־5 תנאי גלריה. תצוגה מאומתת ב־pending הציגה תוכן, תמונה, גילוי, מפה וסימון שאין יעד נהיגה מאומת, ללא קישורים מטעים. אנונימי 404 ו־GD 401. החשבון עבר בדיקות `edit_post` ו־`publish_posts`. אותה רשומה הועברה ל־publish ב־08:04:38 UTC. WordPress החזיר אזהרת sendmail בעת המעבר, אך הסטטוס והשדות אומתו בהצלחה. לא נעשתה פנייה יזומה למפעיל.

- מועמד מאושר SHA-256 `C835A1F327F462BE85DAAE512E6EDFC10A5CB3D53472077EBF5C9A71B91FB78E`.
- גוף HTML `F4FD7AE543C9BB968B489227840FE312FD753EA6352F1452329776101F3D943B`.
- WebP `EB2CC4C0DE25985086E9B2C57CF5652B7364E9B4DFF9B85546AE7ECE02AA7543`, זהה לקובץ הציבורי.
- place-facts: רשומה 764, שינוי 657 אושר כ־operational. 113 רשומות קודמות זהות. חבילת סנכרון ממוקדת כוללת 0 כתיבות, 1 deferred מפני שאין לסטטוס היטל קנוני ב־WordPress; טלפון ואתר כבר תואמים.

## אימות ציבורי

- GeoDirectory REST אנונימי: `publish`, כתובת קנונית, קטגוריה, עיר, קואורדינטות, טלפון, אתר וגלריה עם תמונת ההמחשה בלבד. מדיה ציבורית HTTP 200 וגיבוב זהה.
- Chromium אנונימי ברוחב 390 ו־1440: HTTP 200, RTL, ללא גלילה אופקית, H1, כל הטקסט והקישורים, category/region, title/meta/OG/Twitter, תמונה טעונה וגילוי. iframe של OSM כולל marker מדויק; המפה נטענה בבדיקה נפרדת בשני הגדלים, כולל HTTP 200 לאריחים, סמן MapLibre ירוק במושב קשת ונבדקה חזותית בשני צילומי המסך. לא קיימים קישורי נהיגה Waze או Google Maps. תצוגות נבדקו גם על ידי סוכן האיכות באופן עצמאי.
- הארכיון לינה, אזור גולן וחיפוש "בצל הפקאן" החזירו 200 ומכילים קישור למקום.

## גיבוי ושחזור

תיקיית הראיות המקומית: `C:/Users/avisror/Documents/Codex/2026-12-21/gonorth-2-10/work/issue239/`. כל הקבצים נוצרו בריצה זו: `before.json` (מלאי והוכחת היעדר כפילות לפני יצירה), `place-facts-before.sqlite3` וגיבובים, `quality-review.md`, `quality-pending-final.json`, `quality-pending-preview.json`, `published.json`, `public-rest.json`, `desktop-public.json`, `mobile-public.json`, `archive-checks.json`, `mapinspect.json`, תמונות מסך `quality-desktop-map-confirmed.png` ו־`quality-mobile-map-confirmed.png`.

- החזרה לפרסום קודם: מתוך תיקיית הראיות, `pwsh -File job.ps1 -JobFile rollback-publication-job.json` מחזיר את הרשומה המדויקת ל־pending לאחר בדיקת snapshot, בעלות והרשאות. `guard-published.json` מאמת שומר שחזור ללא כתיבה. לאחר בדיקה מחדש, `gallery-rollback.php` מסיר את אסוציאציית הגלריה בלבד, ושומר את הקובץ. ניתן להעביר את רשומת pending לפח באופן הפיך רק לאחר התאמת ה־snapshot הטרי ל־`rollback-pending-job.json` ובדיקה קנונית.
- `pwsh -File verify-ledger-rollback.ps1` בדיקת guard; `-Apply` מחזיר את עותק מסד הנתונים הקודם רק כאשר הגיבובים והיעדר journal תואמים. הבדיקה עברה. השחזור אינו נדרש במצב התקין.

כל תנאי הפרסום אומתו. שורת המקומות 155 עוברת ל״הוסף״ בתיעוד; המסירה כוללת PR תיעוד נפרד לסקירה ומיזוג. מקורות הסתירה ויעד הנהיגה שלא אומת נשארים מפורטים לעיל.
