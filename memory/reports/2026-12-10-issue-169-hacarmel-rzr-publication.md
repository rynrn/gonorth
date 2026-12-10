# רייזרים הכרמל בדאלית אל־כרמל — 10.12.2026

רשומת GeoDirectory ‏706 פורסמה לאחר ביקורת עצמאית בסיכון L2. הרצת הפרסום העבירה את אותה רשומה מ־`pending` ל־`publish` דרך GeoDirectory REST בחשבון המאומת. כתיבת התוכן והמדיה השתמשה בממשקי WordPress ו־GeoDirectory והפרופיל הראשי נרשם בממשק GoNorth Place Data. [דף המקום](https://gonorth.co.il/places/hacarmel-rzr-daliyat-al-karmel/) · [כרטיס #169](https://github.com/rynrn/gonorth/issues/169)

## אימות המקורות וגרסת הפרסום

- פעילות טיולי השטח בנהיגה עצמית ובליווי מדריך אומתה מול דף העסק וקרמל. מדד ישראל מציין את כתובת טליע חמדאן 17. הדף הממותג מפנה ליעד Waze במרחק כ־2.4 ק״מ מסמן הפרופיל, וקישור קרמל מפנה לשאילתת חיפוש. הסמן באתר מציג את כתובת הרישום, וקיצורי נהיגה הוסתרו עד לאימות נקודת המפגש והחניה. [דף העסק](https://rhacarmel.b144websites.co.il/) · [B144](https://www.b144.co.il/b144_sip/4A1404134470655D4C17011B447065594E/) · [קרמל](https://www.karamel.co.il/רייזרים_הכרמל.asp) · [מדד ישראל](https://mdd.co.il/biz/ryyzrym-hkrml-dalyt-al-krml/)
- הקטגוריה המבוקשת סיורים ופעילויות רשומה באתר כמונח 20 עם הסלאג `tours`. חיפוש המונח `siurim` שמוזכר בכרטיס החזיר מערך ריק ב־GeoDirectory ונתיב הארכיון שלו החזיר HTTP 404. ארכיון `tours` החזיר HTTP 200. [מונח tours](https://gonorth.co.il/wp-json/geodir/v2/places/categories?slug=tours) · [בדיקת siurim](https://gonorth.co.il/wp-json/geodir/v2/places/categories?slug=siurim) · [הארכיון הפעיל](https://gonorth.co.il/places/category/tours/)
- B144 מקשר לפרופיל Google הראשי, שאומת כפעיל ב־Places API (New) והחזיר 5.0 מ־385 ביקורות. מקור הדירוג היחיד הוא הפרופיל הזה. פרופיל סמוך באותו שם זוהה דרך Easy ונבדק כחלק מהבירור. הממשק הוותיק שמזין את תג הדירוג באתר החזיר `REQUEST_DENIED`, ולכן הערך המספרי נכלל בראיות האימות והדף מוצג ללא תג דירוג. [הפרופיל הראשי](https://maps.google.com/?cid=16783544304123811412) · [הפרופיל הסמוך](https://maps.google.com/?cid=4038526720382408174) · [Easy](https://easy.co.il/page/27036944) · [כללי Places API](https://developers.google.com/maps/documentation/places/web-service/policies)
- נסרקו 165 רשומות WordPress, ‏165 GeoDirectory ו־111 place-facts ונמצאו אפס כפילויות. מקור הנתונים הסופי עבר את `tools/validate-place-records.py` עם רשומה אחת וללא שגיאות או אזהרות. התקבלו אישורים מתועדים מסוכן איכות תוכן ומומחה עצמאי לניווט, פרופיל ושיוך. [אישור הביקורת](https://github.com/rynrn/gonorth/issues/169#issuecomment-7579626195)
- הרשומה הממתינה, ההמחשה המקורית ‏707 ושיוכה ל־GeoDirectory ‏29 אומתו ב־16 בדיקות תצוגה. נבדקו הרשאות `edit_post` ו־`publish_posts` בפועל, וכן HTTP 404 אנונימי לפני הפרסום. SHA-256 של קובץ ההמחשה הוא `E9DACD252A6823BDD6A5423B68B6F2FC5A498D57B2804E3FC7CE6BD2BEE26146`. האיור נוצר ללא מקור חזותי חיצוני. גילוי נאות מופיע בגוף העמוד.

## לאחר הפרסום

נבדקו הרשומה הקנונית ודף המקום בגלישה אנונימית. כל 36 הבדיקות עברו, ובהן HTTP 200, תמונה וכיתוב ALT, גילוי, מטא שיתוף, מפה, התאמה לעברית וב־RTL, קישור B144 ושיוכי `tours` ו־`carmel`. הדף הוצג במובייל ברוחב 390 פיקסלים ובדסקטופ ברוחב 1440 פיקסלים. בבדיקה העצמאית נמצא כרטיס אחד עם התמונה המאושרת בקטגוריה, בקטגוריה המסוננת ובארכיון האזור. [קטגוריית סיורים ופעילויות](https://gonorth.co.il/places/category/tours/) · [סיורים בכרמל ובעמק יזרעאל](https://gonorth.co.il/places/category/tours/?gn_region=carmel) · [ארכיון האזור](https://gonorth.co.il/region/carmel/)

## שחזור

לפני הכתיבה נשמר צילום מצב מקומי של המלאי והיכולות. בדיקת השחזור אימתה בעלות, סטטוס ותוכן של רשומה 706, ואת הקשר למדיה 707 ולשיוך GeoDirectory ‏29. במקרה שנדרשת הורדה מהאתר, אפשר להעביר את אותה רשומה ל־`pending` לאחר השוואה לגרסה המאושרת ולאמת HTTP 404. החזרת המצב שלפני היצירה עוברת דרך הסרת שיוך GeoDirectory בלי למחוק את התמונה, העברה לסל של רשומת המקום וניתוק פרטי של המדיה.
