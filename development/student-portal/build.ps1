[CmdletBinding()]
param(
  [string]$RepoRoot = (Join-Path $PSScriptRoot '../..'),
  [switch]$ForGitHubPages
)

$ErrorActionPreference = 'Stop'
$RepoRoot = (Resolve-Path -LiteralPath $RepoRoot).Path
$dist = Join-Path $PSScriptRoot 'dist'
$github = 'https://github.com/ShinyaHaga0910/JDU-Web-Infrastructure/blob/main/'
$gitRoot = @("--git-dir=$RepoRoot/.git", "--work-tree=$RepoRoot")
$revision = & git @gitRoot rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $revision -notmatch '^[a-f0-9]{40}$') { throw 'Cannot identify the source revision.' }
$sourceFiles = @{}
$tracked = & git @gitRoot -c core.quotepath=false ls-files -- course development README.md
if ($LASTEXITCODE -ne 0) { throw 'Cannot list the tracked teaching materials.' }
foreach ($path in $tracked) { $sourceFiles[$path] = $true }

$null = ConvertFrom-Markdown -InputObject '# init'
$pipelineBuilder = [Markdig.MarkdownPipelineBuilder]::new()
$null = [Markdig.MarkdownExtensions]::UseAdvancedExtensions($pipelineBuilder)
$null = [Markdig.MarkdownExtensions]::DisableHtml($pipelineBuilder)
$pipeline = $pipelineBuilder.Build()

$languages = [ordered]@{
  uz = @{
    name = 'Oʻzbekcha'; course = 'Veb infratuzilmasi'; index = 'Oʻquv rejasi'; start = '1-bobni oʻqish'
    intro = 'Boblarni oʻqing, mashqlarni bajaring va mustaqil topshiriqqa oʻting.'
    chapter = 'Darslik'; practice = 'Mashq'; mission = 'Topshiriq'; nextChapter = 'Keyingi bob'; nextPractice = 'Mashqqa oʻtish'; nextMission = 'Topshiriqqa oʻtish'
    previous = 'Oldingi material'; finish = 'Oʻquv rejasiga qaytish'; github = 'GitHubʻda koʻrish'; fallback = 'Bu bob hozircha yapon tilida.'
    setup = 'Muhitni tayyorlash (日本語)'; skip = 'Materialga oʻtish'
  }
  ru = @{
    name = 'Русский'; course = 'Веб-инфраструктура'; index = 'План курса'; start = 'Читать главу 1'
    intro = 'Читайте главы, выполняйте практические упражнения и переходите к самостоятельным заданиям.'
    chapter = 'Учебник'; practice = 'Практика'; mission = 'Задание'; nextChapter = 'Следующая глава'; nextPractice = 'Перейти к практике'; nextMission = 'Перейти к заданию'
    previous = 'Предыдущий материал'; finish = 'Вернуться к плану курса'; github = 'Открыть на GitHub'; fallback = 'Эта глава пока доступна на японском языке.'
    setup = 'Подготовка среды (日本語)'; skip = 'Перейти к материалу'
  }
  ja = @{
    name = '日本語'; course = 'Webインフラストラクチャー'; index = '学習の順番'; start = '第1章を読む'
    intro = '章を読んで手順付きの練習を行い、別の構成を自力で作るミッションへ進みます。'
    chapter = '教科書'; practice = '練習問題'; mission = 'ミッション'; nextChapter = '次の章を読む'; nextPractice = '練習問題に進む'; nextMission = 'ミッションに進む'
    previous = '前の教材'; finish = '学習の順番に戻る'; github = 'GitHubで開く'; fallback = ''
    setup = '演習環境の準備'; skip = '教材本文へ移動'
  }
}
$groups = @(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'sequence.json') -Raw | ConvertFrom-Json -AsHashtable)
$navigation = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'navigation.json') -Raw | ConvertFrom-Json -AsHashtable
$setupWalkthrough = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'setup-walkthrough.json') -Encoding utf8 -Raw | ConvertFrom-Json -AsHashtable
$setupReadme = Get-Content -LiteralPath (Join-Path $RepoRoot 'README.md') -Encoding utf8 -Raw
$setupCommand = [regex]::Match($setupReadme, '(?ms)^#### 学生側のコマンド[ \t]*\r?\n.*?^```bash\r?\n(.*?)^```').Groups[1].Value.Trim()
if (!$setupCommand -or !$setupCommand.EndsWith(' student')) { throw 'Missing the student setup command in README.md.' }
$order = @($groups | ForEach-Object { $_.items })
$groupByItem = @{}
foreach ($group in $groups) {
  foreach ($id in $group.items) { $groupByItem[$id] = $group }
}
$curriculum = Get-Content -LiteralPath (Join-Path $RepoRoot 'course/curriculum.json') -Raw | ConvertFrom-Json -AsHashtable
$chapters = @($curriculum.active_textbook_chapters | ForEach-Object { 'c{0:d2}' -f [int]$_ })
$taskIds = @{}
$tasks = @(
  foreach ($id in $curriculum.active_order) {
    $display = $curriculum.practice_display_ids[$id] ?? $curriculum.mission_display_ids[$id] ?? $id
    $key = $display.ToLowerInvariant()
    $taskIds[$key] = $id
    $key
  }
)
if (($order.Where({$_ -like 'c*'}) -join ',') -cne ($chapters -join ',') -or
    ($order.Where({$_ -notlike 'c*'}) -join ',') -cne ($tasks -join ',')) {
  throw 'The portal sequence does not match the active curriculum.'
}

function Escape([string]$value) { [System.Net.WebUtility]::HtmlEncode($value) }

function IndexFile([string]$language) {
  $defaultLanguage = if ($ForGitHubPages) { 'ja' } else { 'uz' }
  if ($language -eq $defaultLanguage) { return 'index.html' }
  return "$language.html"
}

function PageFile([string]$language, [string]$id) { "$language-$id.html" }

function DisplayId([string]$id) {
  '{0}{1}' -f [char]::ToUpperInvariant($id[0]), [int]$id.Substring(1)
}

function GroupNote($group, [string]$language) {
  if ($group.note) { '<p class="course-note">' + (Escape $group.note[$language]) + '</p>' }
}

function Kind([string]$id) {
  switch ($id[0]) {
    'c' { 'chapter' }
    'p' { 'practice' }
    'm' { 'mission' }
  }
}

function GithubUrl([string]$path, [string]$suffix = '') {
  $encoded = ($path.Split('/') | ForEach-Object { [uri]::EscapeDataString($_) }) -join '/'
  "$github$encoded$suffix"
}

$entries = @{}
$readerBySource = @{}
foreach ($language in @('ja', 'uz', 'ru')) {
  foreach ($id in $order) {
    $kind = Kind $id
    if ($kind -eq 'chapter') {
      $number = $id.Substring(1)
      $prefix = "course/textbook/docs/$language/$number-"
      $matches = @($sourceFiles.Keys.Where({ $_.StartsWith($prefix) -and $_.EndsWith('.md') }))
      if ($matches.Count -gt 1) { throw "Multiple Markdown files found for $language $id." }
      $source = $matches | Select-Object -First 1
    } else {
      $source = "course/labs/docs/$language/$id.md"
    }
    if ($source -and $sourceFiles.ContainsKey($source)) {
      $content = Get-Content -LiteralPath (Join-Path $RepoRoot $source) -Encoding utf8 -Raw
      if ($kind -eq 'mission') {
        $content = $content -replace '(?m)^(#\s+M\d+[^\r\n]*?)[ \t]+[（(][0-9０-９]+[）)][ \t]*(?=\r?$)', '$1'
      }
      $heading = [regex]::Match($content, '(?m)^#\s+([^\r\n]+)').Groups[1].Value.Trim()
      if (!$heading) { throw "Missing H1 in $source." }
      $title = $heading -replace '^(?:第\d+章|[PM]\d+)\s+', ''
      $entry = @{ source = $source; lang = $language; title = $title; content = $content }
      $readerBySource[$source] = $id
    } elseif ($kind -eq 'chapter' -and $language -ne 'ja') {
      $entry = $entries["ja-$id"]
    } else {
      throw "Required Markdown missing for $language $id."
    }
    $entries["$language-$id"] = $entry
  }
}

$assets = @{}
$ec2Screens = Get-Content -LiteralPath (Join-Path $RepoRoot 'course/labs/authoring/p5_screens.json') -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
$registrationScreens = $setupWalkthrough.registration_screens
$registrationAssets = @($registrationScreens.code, $registrationScreens.portal.ja, $registrationScreens.portal.uz, $registrationScreens.complete)
foreach ($step in ($setupWalkthrough.steps + $setupWalkthrough.prompt_steps + $registrationAssets)) {
  $path = 'course/labs/assets/setup/' + $step.file
  if (!$sourceFiles.ContainsKey($path)) { throw "Missing setup screenshot $path." }
  $assets['assets/labs/setup/' + $step.file] = $path
}
function RenderSetupImage($screen, [string]$alt = '', [string]$folder = 'setup') {
  $image = "assets/labs/$folder/" + $screen.file
  $width, $height = $screen.size
  $boxes = $screen.boxes
  if (!$boxes) { $boxes = ,$screen.box }
  $rectangles = foreach ($box in $boxes) {
    $x, $y, $boxWidth, $boxHeight = $box
    "<rect x=""$x"" y=""$y"" width=""$boxWidth"" height=""$boxHeight"" vector-effect=""non-scaling-stroke""></rect>"
  }
  @"
<div class="setup-screen">
<img src="$image" width="$width" height="$height" alt="$(Escape $alt)" loading="lazy">
<svg viewBox="0 0 $width $height" aria-hidden="true" focusable="false">
$($rectangles -join '')
</svg>
</div>
"@
}

function RenderSetupFigure($screen, [string]$language) {
  @"
<figure>
$(RenderSetupImage $screen $screen.alt[$language])
<figcaption>$(Escape $screen.caption[$language])</figcaption>
</figure>
"@
}

function RenderSetupSteps($steps, [string]$language) {
  foreach ($step in $steps) {
    @"
<li>
<p>$(Escape $step.text[$language])</p>
$(RenderSetupImage $step)
</li>
"@
  }
}

function RenderMarkdown($entry, [string]$language) {
  $markdown = $entry.content -replace '(?ms)^<!-- jdu:top:start -->\r?\n.*?^<!-- jdu:top:end -->\r?\n', ''
  $markdown = $markdown -replace '(?ms)^<!-- jdu:bottom:start -->\r?\n.*?^<!-- jdu:bottom:end -->', "`nJDUCOURSEPOSITION`n"
  $document = [Markdig.Markdown]::Parse($markdown, $pipeline)
  $baseUri = [uri]("https://course.invalid/" + $entry.source)
  foreach ($link in [Markdig.Syntax.MarkdownObjectExtensions]::Descendants[Markdig.Syntax.Inlines.LinkInline]($document)) {
    if (!$link.Url -or $link.Url.StartsWith('#')) { continue }
    $target = [uri]::new($baseUri, $link.Url)
    if ($target.Scheme -notin @('http', 'https', 'mailto')) {
      $link.Url = '#'
      continue
    }
    if ($target.Host -ne 'course.invalid') { continue }

    $path = [uri]::UnescapeDataString($target.AbsolutePath.TrimStart('/'))
    $suffix = $target.Query + $target.Fragment
    if ($link.IsImage) {
      if ($path -notmatch '^course/(textbook|labs)/assets/.+\.(png|jpe?g|gif|webp|svg)$' -or
          !$sourceFiles.ContainsKey($path)) { throw "Unsupported image $path in $($entry.source)." }
      $assetId = 'assets/' + ($path -replace '^course/(textbook|labs)/assets/', '$1/')
      $assets[$assetId] = $path
      $link.Url = $assetId + $suffix
      continue
    }
    if ($readerBySource.ContainsKey($path)) {
      $linkedId = $readerBySource[$path]
      $linkLanguage = $language
      if ($entry.source -match '^course/labs/' -and $path -match '^course/labs/docs/(ja|uz|ru)/' -and
          $Matches[1] -ne $entry.lang) { $linkLanguage = $Matches[1] }
      $link.Url = (PageFile $linkLanguage $linkedId) + $suffix
    } elseif ($path -match '^course/textbook/output/pdf/web_textbook_ch(\d\d)_[a-z]{2}\.pdf$' -and !$suffix) {
      $link.Url = PageFile $language "c$($Matches[1])"
    } elseif ($path -eq 'course/textbook/README.md' -or
              $path -match '^course/labs/docs/(ja|uz|ru)/(practice|missions)\.md$') {
      $link.Url = IndexFile $language
    } else {
      if (!$sourceFiles.ContainsKey($path)) { throw "Broken source link $path in $($entry.source)." }
      $link.Url = GithubUrl $path $suffix
    }
  }
  $html = [Markdig.Markdown]::ToHtml($document, $pipeline)
  if ($entry.source.EndsWith('/p5.md')) {
    foreach ($screen in $ec2Screens) {
      $src = 'assets/labs/shared/' + $screen.file
      $pattern = '<p><img src="' + [regex]::Escape($src) + '" alt="([^"]*)" /></p>'
      $html = $html -creplace $pattern, {
        $photo = RenderSetupImage $screen ([Net.WebUtility]::HtmlDecode($_.Groups[1].Value)) 'shared'
        "<a class=""ec2-photo"" href=""$src"">$photo</a>"
      }
    }
  }
  $serverLabel = '<strong>([^<]+)</strong>(（| \()jdu-web-infrastructure-student-xxxxx-<strong>(web|db|dns|bastion|repo)</strong>'
  $html = $html -creplace $serverLabel, '<strong class="server-role-$3">$1</strong>$2jdu-web-infrastructure-student-xxxxx-<strong class="server-role-$3">$3</strong>'
  if ($html.Contains('class="language-copy-value"')) {
    # Each P4 inventory record is a heading, four labelled values, and a checkbox instruction.
    $recordPattern = '(?m)^<h5\b[^>]*>[^<]+</h5>\r?\n(?:<p><strong>[^<]+</strong></p>\r?\n<pre><code class="language-copy-value">[^<]+</code></pre>\r?\n){4}<p><strong>[^<]+</strong> · [^<]+</p>'
    $html = $html -creplace $recordPattern, '<div class="inventory-record">$0</div>'
  }
  return $html.Replace('<table>', '<div class="table-scroll" tabindex="0"><table>').Replace('</table>', '</table></div>')
}

function ItemLinks($group, [string]$language, [string]$active, [switch]$showKind) {
  $labels = $languages[$language]
  foreach ($id in $group.items) {
    $href = PageFile $language $id
    $displayId = DisplayId $id
    $title = Escape $entries["$language-$id"].title
    $current = if ($id -eq $active) { ' aria-current="page"' } else { '' }
    $kind = if ($showKind) { '<span class="item-kind">' + (Escape $labels[(Kind $id)]) + '</span>' } else { '' }
    "<li><a href=""$href""$current><span class=""code"">$displayId</span><span class=""item-title"">$title</span>$kind</a></li>"
  }
}

function Shell([string]$language, [string]$title, [string]$body, [string]$active = '') {
  $labels = $languages[$language]
  $indexHref = IndexFile $language
  $switcher = foreach ($languageKey in $languages.Keys) {
    $url = if ($active) { PageFile $languageKey $active } else { IndexFile $languageKey }
    $current = if ($languageKey -eq $language) { ' aria-current="page"' } else { '' }
    $name = Escape $languages[$languageKey].name
    "<a href=""$url"" lang=""$languageKey"" hreflang=""$languageKey""$current>$name</a>"
  }
  $menu = for ($groupIndex = 0; $groupIndex -lt $groups.Count; $groupIndex++) {
    $group = $groups[$groupIndex]
    $number = $groupIndex + 3
    $open = if ($active -in $group.items) { ' open' } else { '' }
    $name = Escape $group.titles[$language]
    $links = (ItemLinks $group $language $active) -join ""
    "<details$open><summary>${number}． $name</summary><ul>$links</ul></details>"
  }
  $portalName = Escape $labels.course
  $indexName = Escape $labels.index
  $skip = Escape $labels.skip
  $readingStyle = if ($ForGitHubPages) { '<link rel="stylesheet" href="assets/reading.css">' }
  $portalStylesheet = if ($ForGitHubPages) { "portal.css?v=$revision" } else { 'portal.css' }
  $copyPolicy = if ($ForGitHubPages -and $active -eq 'p4') { "; script-src 'self'" } else { '' }
  $copyScript = if ($copyPolicy) { "<script src=""copy-values.js?v=$revision"" defer></script>" }
  $brandName = if ($ForGitHubPages) { '' } else { $portalName }
  $indexCurrent = if (!$active) { ' aria-current="page"' } else { '' }
  $setupCurrent = if ($active -eq 'setup') { ' aria-current="page"' } else { '' }
  $setupHref = PageFile $language 'setup'
  $setupName = Escape $navigation[$language].setup
  $sidebarPageLinks = @"
<div class="sidebar-page-links">
<a class="sidebar-home" href="$indexHref"$indexCurrent>1． $indexName</a>
<a class="sidebar-home" href="$setupHref"$setupCurrent>2． $setupName</a>
</div>
"@
  $pageLayout = if ($ForGitHubPages -and !$active) {
    "<main id=""main"" class=""course-plan"" tabindex=""-1"">$body</main>"
  } else {
    "<div class=""layout""><nav class=""sidebar"" aria-label=""$indexName"">$sidebarPageLinks$($menu -join '')</nav><main id=""main"" tabindex=""-1"">$body</main></div>"
  }
@"
<!doctype html>
<html lang="$language">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self' file:; font-src 'self' file:; img-src 'self' file: https:; base-uri 'none'; form-action 'none'$copyPolicy">
<meta name="source-revision" content="$revision">
<title>$(Escape $title) · JDU</title>
<link rel="stylesheet" href="$portalStylesheet">
$readingStyle
$copyScript
</head>
<body>
<a class="skip" href="#main">$skip</a>
<header><div class="bar"><a class="brand" href="$indexHref"><span>JDU</span>$brandName</a><nav class="languages" aria-label="Language">$($switcher -join '')</nav></div></header>
$pageLayout
</body>
</html>
"@
}

# The build owns this exact output directory. Clear it so removed pages and assets stay removed.
if (Test-Path -LiteralPath $dist) {
  $oldDist = Get-Item -LiteralPath $dist
  if ($oldDist.FullName -cne $dist -or ($oldDist.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'The output directory must be a regular dist directory next to the build script.'
  }
  Remove-Item -LiteralPath $dist -Recurse -Force
}
New-Item -ItemType Directory -Path $dist | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'portal.css') -Destination $dist
if ($ForGitHubPages) {
  Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'copy-values.js') -Destination $dist
}

foreach ($language in $languages.Keys) {
  $labels = $languages[$language]
  $navWords = $navigation[$language]
  $portalName = Escape $labels.course
  $start = Escape $labels.start
  $firstHref = PageFile $language $order[0]
  $setupHref = PageFile $language 'setup'
  $setupName = Escape $navWords.setup
  $setupItem = '<p class="course-setup"><a href="' + $setupHref + '">' + $setupName + '</a></p>'
  $intro = Escape $labels.intro
  $units = for ($groupIndex = 0; $groupIndex -lt $groups.Count; $groupIndex++) {
    $group = $groups[$groupIndex]
    '<section class="unit"><h2>' + ($groupIndex + 1) + '. ' + (Escape $group.titles[$language]) +
      '</h2><ol>' + ((ItemLinks $group $language '' -showKind) -join '') + '</ol>' +
      (GroupNote $group $language) + '</section>'
  }
  $body = if ($ForGitHubPages) {
    "<h1>$portalName</h1>$setupItem" + ($units -join "")
  } else {
    "<section class=""hero""><h1>$portalName</h1><p>$intro</p></section>$setupItem" + ($units -join "")
  }
  Set-Content -LiteralPath (Join-Path $dist (IndexFile $language)) -Encoding utf8 -Value (Shell $language $labels.course $body)
  $setupClass = if ($ForGitHubPages) { 'markdown markdown-body' } else { 'markdown' }
  $setupSteps = RenderSetupSteps $setupWalkthrough.steps $language
  $promptSteps = RenderSetupSteps $setupWalkthrough.prompt_steps $language
  $pasteScreen = if ($language -eq 'ja') { $registrationScreens.portal.ja } else { $registrationScreens.portal.uz }
  $registrationFigures = @{
    2 = (RenderSetupFigure $registrationScreens.code $language) + (RenderSetupFigure $pasteScreen $language)
    3 = RenderSetupFigure $registrationScreens.complete $language
  }
  $registrationSteps = for ($i = 0; $i -lt $navWords.registration_steps.Count; $i++) {
    $instruction = Escape $navWords.registration_steps[$i]
    if ($i -eq 0 -and $navigation.grading_url) {
      $gradingHome = Escape ([uri]::new([uri]$navigation.grading_url, '/').AbsoluteUri)
      "<li><p>$instruction</p><p><a class=""button primary"" href=""$gradingHome"">$(Escape $navWords.registration_open)</a></p></li>"
    } elseif ($registrationFigures.ContainsKey($i)) {
      "<li><p>$instruction</p>$($registrationFigures[$i])</li>"
    } else {
      "<li><p>$instruction</p></li>"
    }
  }
  $setupBody = @"
<div class="reader"><article lang="$language" class="$setupClass">
<h1>$setupName</h1>
<h2>$(Escape $setupWalkthrough.labels[$language].heading)</h2>
<ol class="setup-steps">
$($setupSteps -join "`n")
</ol>
<h2>$(Escape $setupWalkthrough.labels[$language].command)</h2>
<p>$(Escape $navWords.setup_intro)</p>
<pre><code class="language-bash">$(Escape $setupCommand)</code></pre>
<h3>$(Escape $setupWalkthrough.labels[$language].prompts)</h3>
<ol class="setup-steps">
$($promptSteps -join "`n")
</ol>
<p>$(Escape $navWords.setup_finish)</p>
<p><a href="$(GithubUrl 'README.md' '#学生側のコマンド')">$(Escape $labels.github)</a></p>
<h2 id="grading-registration">$(Escape $navWords.registration_title)</h2>
<ol>
$($registrationSteps -join "`n")
</ol>
<nav class="pager"><a rel="next" class="button primary" href="$firstHref">$(Escape $navWords.next)（C1）</a>
<a class="button" href="$(IndexFile $language)">$(Escape $navWords.contents)</a></nav>
</article></div>
"@
  Set-Content -LiteralPath (Join-Path $dist $setupHref) -Encoding utf8 -Value (Shell $language $navWords.setup $setupBody 'setup')

  for ($i = 0; $i -lt $order.Count; $i++) {
    $id = $order[$i]
    $entry = $entries["$language-$id"]
    $previous = if ($i -gt 0) {
      $previousId = $order[$i - 1]
      '<a class="button" rel="prev" href="' + (PageFile $language $previousId) + '"><small>← ' +
        (Escape $navWords.previous) + '</small>' + (DisplayId $previousId) + ' ' +
        (Escape $entries["$language-$previousId"].title) + '</a>'
    } else {
      '<a class="button" rel="prev" href="' + $setupHref + '"><small>← ' +
        (Escape $navWords.previous) + '</small>' + $setupName + '</a>'
    }
    $next = if ($i + 1 -lt $order.Count) {
      $nextId = $order[$i + 1]
      '<a class="button primary" rel="next" href="' + (PageFile $language $nextId) + '"><small>' +
        (Escape $navWords.next) + ' →</small>' + (DisplayId $nextId) + ' ' +
        (Escape $entries["$language-$nextId"].title) + '</a>'
    } else { '' }
    $notice = if ($entry.lang -ne $language) { '<p class="notice">' + (Escape $labels.fallback) + '</p>' } else { '' }
    $label = Escape $labels[(Kind $id)]
    $sourceLink = Escape (GithubUrl $entry.source)
    $sourceLabel = Escape $labels.github
    $fileCode = DisplayId $id
    $lessonNote = GroupNote $groupByItem[$id] $language
    $articleClass = if ($ForGitHubPages) { 'markdown markdown-body' } else { 'markdown' }
    $grading = if ($taskIds.ContainsKey($id)) {
      $gradingUrl = if ($navigation.grading_url) {
        "$($navigation.grading_url)?lang=$language&task_id=$($taskIds[$id])"
      } else { $navigation.grading_guide_url }
      '<h2>' + (Escape $navWords.grading) + '</h2><p><a class="button primary" href="' + (Escape $gradingUrl) +
        '">' + (Escape $navWords.grade) + '</a></p>'
    }
    $neighbours = Escape $navWords.neighbours
    $indexLabel = Escape $navWords.contents
    $indexHref = IndexFile $language
    $controls = @"
<section class="course-navigation">
$grading
$lessonNote
<h2>$neighbours</h2>
<nav class="pager" aria-label="$neighbours">$previous$next</nav>
<h2>$indexLabel</h2>
<p><a class="button primary" href="$indexHref">$indexLabel</a></p>
</section>
"@
    $documentHtml = RenderMarkdown $entry $language
    $marker = '<p>JDUCOURSEPOSITION</p>'
    if ($documentHtml.Contains($marker)) {
      $documentHtml = $documentHtml.Replace($marker, $controls)
    } else {
      $documentHtml += $controls
    }
    $body = @"
<div class="reader">
<div class="reader-bar"><span>$fileCode · $label</span><a href="$sourceLink">$sourceLabel ↗</a></div>
$notice
<article lang="$($entry.lang)" class="$articleClass">
$documentHtml
</article>
</div>
"@
    Set-Content -LiteralPath (Join-Path $dist (PageFile $language $id)) -Encoding utf8 -Value (Shell $language $entry.title $body $id)
  }
}

foreach ($key in $assets.Keys) {
  $destination = Join-Path $dist $key
  New-Item -ItemType Directory -Force -Path (Split-Path $destination) | Out-Null
  Copy-Item -LiteralPath (Join-Path $RepoRoot $assets[$key]) -Destination $destination
}
Write-Output "Built $($order.Count) materials × $($languages.Count) languages with $($assets.Count) referenced images."
