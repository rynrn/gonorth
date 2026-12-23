# gonorth.co.il — Progress Tracker

> Update this file as tasks are completed. Move items from [ ] to [x] and add a completion date.

---

## Phase 1 — Foundation
- [x] WordPress install on hosting — 2026-04-06
- [x] Configure RTL + Hebrew language (he_IL) — 2026-04-06
- [x] Install and configure theme (Astra + GoNorth child theme) — 2026-04-06
- [x] Install Elementor Free — 2026-04-06
- [x] Install and configure Yoast SEO — 2026-04-06
- [x] Install Wordfence (security) — 2026-04-06
- [x] Install UpdraftPlus (backups) — 2026-04-06
- [x] Set site name, tagline, permalink structure — 2026-04-06
- [x] Set up gonorth.co.il domain pointing (DNS) — 2026-04-07
- [x] Apply GoNorth brand CSS — colors, fonts, RTL — 2026-04-06

## Phase 2 — Directory & Map
- [x] Install GeoDirectory plugin — 2026-04-06
- [x] Create listing categories: אטרקציות, לינה, אוכל, סיורים — 2026-04-06
- [x] Configure Google Maps API key — 2026-04-10
- [x] Set up map display on directory pages — 2026-04-10
- [x] Configure front-end business submission form — 2026-04-10
- [x] Set up admin approval workflow for new listings — 2026-04-10 (default_status=pending מוגדר)
- [x] Ratings — דירוגים מגוגל בלבד (GeoDirectory reviews מושבתים) — 2026-04-11

## Phase 3 — Bookings
- [x] Install WooCommerce — 2026-04-06
- [x] Install Amelia booking plugin — 2026-04-06
- [ ] Configure payment gateway (Tranzila or PayPlus)
- [ ] Install MotoPress Hotel Booking for accommodation
- [ ] Test full booking flow end-to-end

## Phase 2.5 — Design Polish (added 2026-04-06)
- [x] GeoDirectory category page design — hero + branded cards + filter — 2026-04-06
- [x] GeoDirectory single listing page — hero, breadcrumb, action bar — 2026-04-06
- [x] Hebrew translations (פרופיל, ביקורות, etc.) — 2026-04-06
- [x] Fix category permalink structure (/places/category/slug/) — 2026-04-06
- [x] Update nav menu + header.php + front-page.php category URLs — 2026-04-06

## Phase 4 — Content & Blog
- [x] Create blog post categories (טיולים, אוכל, לינה, אטרקציות, מדריכים) — 2026-04-06
- [x] Design homepage layout — custom PHP template (front-page.php) — 2026-04-06
- [x] Create article page template — custom PHP template (single.php) — 2026-04-06
- [x] Add at least 5 seed listings to the directory — 2026-04-07
- [x] Publish at least 3 blog articles before launch — 2026-04-07

## Phase 4.5 — Performance Optimization (added 2026-04-19)

> **מצב נוכחי:** LCP 9.8s / FCP 9.3s / Speed Index 9.3s — אדום קריטי. TBT=0, CLS=0 — תקין.
> **מטרה:** LCP < 2.5s, FCP < 1.8s

### שלב א׳ — תיקוני שרת ומטמון (השפעה הכי גדולה)
- [ ] בדוק ש-WP Super Cache מחזיר קבצים סטטיים (לא PHP דינמי) — בדוק header: `X-Cache: HIT`
- [ ] הפעל Autoptimize: Defer JS, Inline Critical CSS, Remove Google Fonts (נטען מקומי)
- [ ] הוסף `preconnect` ל-Google Fonts + Google Maps ב-`<head>`
- [ ] בדוק TTFB בכלי נפרד (GTmetrix) — אם >2s, בעיה בשרת/PHP

### שלב ב׳ — תמונות (LCP הגדול ביותר)
- [ ] זהה את ה-LCP element (בד"כ תמונת hero) ואמת שיש לו `loading="eager"` + `fetchpriority="high"`
- [ ] כל תמונות Hero — המר ל-WebP, דחוס מתחת ל-150KB
- [ ] הפעל Lazy Loading על שאר התמונות (Smush)
- [ ] הוסף `width` + `height` לכל תגי `<img>` (מונע CLS)

### שלב ג׳ — עומק (אם השלבים הקודמים לא מספיקים)
- [ ] התקן Redis Object Cache (חוסך שאילתות DB)
- [ ] בחן עבור Cloudflare CDN (מקצר מרחק גיאוגרפי)
- [ ] פרופיל שאילתות SQL איטיות (`EXPLAIN` על שאילתות GeoDirectory)

## Phase 5 — Pre-launch
- [x] Mobile responsiveness review — 2026-04-12
- [x] RTL layout QA across all pages — 2026-04-12
- [x] SEO: meta titles + descriptions for main pages — 2026-05-07 (כל 5 דפים ראשיים, sitemap פעיל)
- [x] Performance test (target <3s load time) — 2026-05-07 (935ms ✅, תמונות דחוסו 11MB→440KB + 9.4MB→996KB, preconnect נוסף)
- [ ] Set up Google Analytics / Search Console — ממתין ל-Measurement ID מהמשתמש
- [x] Final content review — 2026-05-07 (12 listings נבדקו, 10 PASS, 2 תוקנו)
- [x] Create a logo for the website — 2026-04-06
- [x] Update favicon for the website — 2026-04-06
- [x] Write and publish Accessibility Statement page (הצהרת נגישות) — 2026-04-06
- [x] Install accessibility widget (UserWay) — 2026-04-06
- [x] Add cookie consent banner + Privacy Policy page — 2026-04-06
- [x] Accessibility validation — 2026-05-07 (Skip to Content נוסף, aria-labels תוקנו, dir כפול הוסר, CSS v1.5.0)
- [x] הסרת אימוג'ים מכל האתר — 2026-05-07 (נקי בDB, אימוג'י אחד הוסר מ-single.php)
- [x] תרגום מלא לעברית של ממשק האתר — 2026-05-07 (35 מחרוזות הוספו ל-functions.php)
- [ ] תיקון Nginx Cache-Control TTL — דורש גישת root לשרת (ראה הוראות למטה)
- [ ] Launch

### הוראות ידניות שנותרו
**Nginx Cache-Control** — הוסף לקובץ `/etc/nginx/sites-available/gonorth` לפני שורת `listen 443`:
```nginx
location ~* \.(jpg|jpeg|png|gif|ico|webp|svg|woff|woff2|ttf|eot)$ {
    expires 30d;
    add_header Cache-Control "public, max-age=2592000, immutable";
    access_log off;
}
location ~* \.(css|js)$ {
    expires 7d;
    add_header Cache-Control "public, max-age=604800";
    access_log off;
}
```
לאחר מכן: `sudo nginx -t && sudo systemctl reload nginx`

## באגים לתיקון (Bugs Backlog)

- [x] **שינוי שם האתר מ-"gonorth" לשם עברי**: לחשוב על שם עברי מתאים, לעדכן ב-header, ולתקן את ה-footer שבו השם מופיע פעמיים — 2026-04-12


## Phase 6 — Monetization (future)
- [ ] Enable GeoDirectory paid listing packages
- [ ] Install Advanced Ads for banner advertising
- [ ] Set up WooCommerce commission rules for bookings
- [ ] Define pricing tiers for featured listings

---

## Completed Tasks

- [x] SSH key-based server access configured — 2026-04-05
- [x] server.config.json + SSH alias 'gonorth' set up — 2026-04-05
- [x] All skills created (wp-theme, wp-designer, wp-content, wp-seo, wp-listing, wp-security, wp-performance, wp-plugin, wp-monetize) — 2026-04-05
- [x] All agents created (orchestrator, dev, designer, content, listings, seo, security, performance, plugin, cfo, social-media) — 2026-04-05
- [x] Design mockups created and approved (homepage, listings, single listing) — 2026-04-06
- [x] WordPress core + Hebrew RTL configured — 2026-04-06
- [x] Astra + GoNorth child theme installed and active — 2026-04-06
- [x] GoNorth brand CSS applied (colors, fonts, RTL) — 2026-04-06
- [x] Core plugins installed: Elementor, Yoast SEO, Wordfence, UpdraftPlus — 2026-04-06
- [x] Directory plugins installed: GeoDirectory, WooCommerce, Amelia — 2026-04-06
- [x] Performance plugins installed: WP Super Cache, Autoptimize, Smush — 2026-04-06
- [x] All listing categories created in GeoDirectory — 2026-04-06
- [x] All blog categories created — 2026-04-06
- [x] Core pages created: דף הבית, מקומות, בלוג, אודות, צור קשר, הוסף מקום — 2026-04-06
- [x] Main navigation menu created — 2026-04-06

## 2026-05-07 — Blog Content Drop (5 SEO Articles Published)

- [x] Article 94: 10 אטרקציות מומלצות בגליל לחופשת משפחה (636 words)
- [x] Article 95: מסלול טיול ברמת הגולן - מהבניאס ועד תל פארס (662 words)
- [x] Article 96: 5 מסלולי הליכה בגליל העליון שחייבים לנסות (624 words)
- [x] Article 97: לינה בצפון ישראל - המדריך המלא לצימרים ואחוזות (642 words)
- [x] Article 98: חוויות קולינריות בצפון - מסעדות, שווקים ויקבים שכדאי להכיר (673 words)
- [x] All 5 published with status=publish, Hebrew RTL, H2/H3 structure, SEO excerpts under 160 chars
- [x] Keywords covered: אטרקציות בצפון, טיולים בגליל, מסלולי טיול, לינה בצפון, מסעדות בצפון, יקבי גליל

## 2026-09-26 — Organization-wide read-only audit

- [x] All12 organization agents completed detailed Hebrew reports answering the9 user questions, with evidence, priorities and30/60/90plans.
- [x] Consolidated TL;DR, candidate places, report index and standalone RTL HTML saved under memory/reports/2026-09-26-organization-audit-2230/.
- [x] Updated memory pointers; live site and GitHub were unchanged.
- [ ] Implementation of audit recommendations remains separate: see memory/reports/2026-09-26-organization-audit-2230/README.md.

## 2026-09-26 — Audit findings converted to GitHub issues

- [x] Created parent #74 and 24 linked work issues #75–#98 with priorities, professional owners, dependencies and acceptance checks.
- [x] Updated existing #31, #46 and #70 without duplicating their scope; read back and verified all 28 issue bodies.
- [x] Saved the issue map in memory/reports/2026-09-26-organization-issues-created.md and updated memory.
- [ ] Website implementation remains tracked under https://github.com/rynrn/gonorth/issues/74.

## 2026-12-17 — פרסום מקום ביבנאל

- [x] [#226](https://github.com/rynrn/gonorth/issues/226) — צימר בשדות, רשומה 743 פורסמה ונבדקה בדף הציבורי ובמובייל. [דף המקום](https://gonorth.co.il/places/zimmer-basadot/) · [דוח](memory/reports/2026-12-17-zimmer-basadot-226.md).

## 2026-12-23 — פרסום בית יגאל אלון

- [x] [#242](https://github.com/rynrn/gonorth/issues/242) — בית יגאל אלון בגינוסר, רשומה 769 פורסמה לאחר ביקורת עצמאית ואומתה במובייל ובמחשב. [דף המקום](https://gonorth.co.il/places/yigal-allon-centre-ginosar/) · [דוח](memory/reports/2026-12-23-issue-242-yigal-allon-centre.md).
