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
  if($html.Content -notmatch 'rel="alternate"\s+type="text/markdown"' -or $html.Content -notmatch 'class="gn-markdown-discovery"') { throw "No HTML discovery hints: $path" }
  if($warmHtml.Content -notmatch 'rel="alternate"\s+type="text/markdown"') { throw "Warm HTML lost discovery hints: $path" }
}
$search=Fetch '/places/?s=%D7%A1%D7%95%D7%9E%D7%A7'
if($search.Content -notmatch 'href="[^"]*somek-winery/\?gn_format=markdown"[^>]*class="gn-card__markdown"') { throw 'No direct Markdown on search card' }
$special=Fetch '/open-saturday/?gn_format=markdown'
if((HeaderType $special) -notlike 'text/html*' -or $special.Content -match 'rel="alternate"\s+type="text/markdown"') { throw 'Unsupported dynamic page advertised Markdown' }
$hint=Fetch '/llms.txt'
foreach($value in 'Accept: text/markdown','?gn_format=markdown','/places/category/yakavim/','/gd_place-sitemap.xml') {
  if(!$hint.Content.Contains($value)) { throw "Missing llms.txt hint: $value" }
}
'PASS: four public templates, HTML/Markdown cache isolation, search card, dynamic fallback and llms.txt'