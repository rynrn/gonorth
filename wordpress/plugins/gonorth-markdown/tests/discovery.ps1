param([string]$Base='https://gonorth.co.il')
$ErrorActionPreference='Stop'
$page="$Base/places/somek-winery/"
$direct="${page}?gn_format=markdown"
function Get-Response([string]$Url,[string]$Accept='text/html') {
    $r=Invoke-WebRequest -UseBasicParsing -Uri $Url -Headers @{ Accept=$Accept } -TimeoutSec 25
    return @{ Type=[string]$r.Headers['Content-Type']; Body=$r.Content; Robots=[string]$r.Headers['X-Robots-Tag']; Cache=[string]$r.Headers['Cache-Control'] }
}
$actual=Get-Response $direct
if($actual.Type -notlike 'text/markdown*') { throw "Direct URL expected text/markdown, got $($actual.Type)" }
if($actual.Cache -notlike '*no-store*' -or $actual.Robots -notlike '*noindex*') { throw 'Missing no-store or noindex on direct URL' }
$negotiated=Get-Response $page 'text/markdown'
if($negotiated.Type -notlike 'text/markdown*' -or $negotiated.Body -cne $actual.Body) { throw 'Negotiated and direct Markdown differ' }
$html=Get-Response $page
if($html.Type -notlike 'text/html*' -or $html.Body -notmatch 'class="gn-footer__markdown"' -or -not $html.Body.Contains($direct)) { throw 'No direct link in HTML' }
if($html.Body -match 'gn-markdown-discovery|gn-card__markdown' -or [regex]::Match($html.Body,'(?s)<footer\b[^>]*class="gn-footer"[^>]*>.*?</footer>').Value -notmatch 'class="gn-footer__markdown"') { throw 'Visible link is not footer-only' }
if(($html.Body | Select-String 'class="gn-footer__markdown"' -AllMatches).Matches.Count -ne 1) { throw 'Expected exactly one visible link' }
foreach($url in @("$Base/?gn_format=markdown","${page}?gn_format[]=markdown")) {
    $unrelated=Get-Response $url
    if($unrelated.Type -notlike 'text/html*') { throw "Unexpected Markdown for $url" }
}
if((Get-Response $page 'text/markdown;q=0, text/html').Type -notlike 'text/html*') { throw 'Ordinary negotiation regressed' }
'PASS: direct Markdown, HTML link, source parity, cache and robots, unrelated URLs and q=0'
