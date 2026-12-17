param([string]$Base='https://gonorth.co.il')
$ErrorActionPreference='Stop'
function Fetch([string]$path,[string]$accept='text/html') {
  Invoke-WebRequest -UseBasicParsing -Uri "$Base$path" -Headers @{Accept=$accept} -TimeoutSec 25
}
function HeaderType($r) { [string]$r.Headers['Content-Type'] }
foreach($path in '/places/somek-winery/','/places/zimmer-basadot/','/agamon-hahula-guide/','/about/') {
  $html=Fetch $path
  $direct=Fetch "${path}?gn_format=markdown"
  $negotiated=Fetch $path 'text/markdown'
  $warmHtml=Fetch $path
  if((HeaderType $html) -notlike 'text/html*' -or (HeaderType $warmHtml) -notlike 'text/html*') { throw "Ordinary HTML failed: $path" }
  if((HeaderType $direct) -notlike 'text/markdown*' -or (HeaderType $negotiated) -notlike 'text/markdown*' -or $direct.Content -cne $negotiated.Content) { throw "Markdown parity failed: $path" }
  foreach($response in $html,$warmHtml) {
    $body=$response.Content
    if($body -notmatch 'rel="alternate"\s+type="text/markdown"') { throw "No head alternate: $path" }
    if($body -match 'gn-markdown-discovery|gn-card__markdown') { throw "Legacy visible link: $path" }
    $footer=[regex]::Match($body,'(?s)<footer\b[^>]*class="gn-footer"[^>]*>.*?</footer>').Value
    if([regex]::Matches($body,'class="gn-footer__markdown"').Count -ne 1 -or $footer -notmatch 'href="[^"]*\?gn_format=markdown"[^>]*class="gn-footer__markdown"') { throw "Expected exactly one Markdown link, inside footer: $path" }
  }
}
foreach($listing in '/','/blog/','/places/category/yakavim/','/places/?s=%D7%A1%D7%95%D7%9E%D7%A7') {
  if((Fetch $listing).Content -match 'gn-markdown-discovery|gn-card__markdown|gn-footer__markdown') { throw "Unexpected visible Markdown link: $listing" }
}
$special=Fetch '/open-saturday/?gn_format=markdown'
if((HeaderType $special) -notlike 'text/html*' -or $special.Content -match 'rel="alternate"\s+type="text/markdown"') { throw 'Unsupported dynamic page advertised Markdown' }
$hint=Fetch '/llms.txt'
foreach($value in 'Accept: text/markdown','?gn_format=markdown','/places/category/yakavim/','/gd_place-sitemap.xml') {
  if(!$hint.Content.Contains($value)) { throw "Missing llms.txt hint: $value" }
}
'PASS: four public templates, HTML/Markdown cache isolation, footer-only discovery, listing and dynamic fallback and llms.txt'