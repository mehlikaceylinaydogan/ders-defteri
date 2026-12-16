-- Ders Defteri v2: school calendar (iCal) + notes, views: home, course, settings, uni (school picker)
local events = {}
local courses = {}
local started = false
local restoredView = nil  -- gorunum/dil degisince yenilenen sayfa, acik oldugu gorunumle geri gelir
local offset = 0
local view = 'mini'
local zSet = false
local cur = 1
local shift = 0
local tipIdx = 0
local lastSync = nil
local loadStart = os.time()
local tries = 0
local err = nil
local notes = {}
local npage = 0
local editing = nil
local names = {}
local order = {}

THEMES = {'pembe','mavi','yesil','sari','lila'}
-- Tasarim (pastel / sade) x mod (acik / koyu) x renk: build2.py bu tabloyu tools/tema.py'den doldurur
-- @PALETTES@
-- Okul listesi (Ayarlar > Okulun): build2.py bu tabloyu tools/okullar.py'den doldurur
-- @UNIS@

local function V(name) return SKIN:GetVariable(name) or '' end
local function set(k, v) SKIN:Bang('!SetVariable', k, v) end
local function dot(i) return V('Dot' .. (((i - 1) % 8) + 1)) end

-- ---------- files on any Windows user name ----------
-- Lua's io.open gets the path as UTF-8, but Windows reads it in the old ANSI code page,
-- so with a user name like "Çağla" or "Gülşen" nothing could be saved: added courses
-- vanished and the colour never changed. Try the path in the Turkish and Western code
-- pages too, and if that still fails keep the text in Variables.inc with Rainmeter's own
-- writer, which handles every path.
local rawOpen = io.open
local TR = {[0x11E] = 0xD0, [0x11F] = 0xF0, [0x130] = 0xDD, [0x131] = 0xFD, [0x15E] = 0xDE, [0x15F] = 0xFE}
local function toCp(s, turkish)
  local out, i = {}, 1
  while i <= #s do
    local c = s:byte(i)
    local cp, n
    if c < 0x80 then cp, n = c, 1
    elseif c >= 0xC2 and c < 0xE0 and i < #s then cp, n = (c - 0xC0) * 64 + (s:byte(i + 1) - 0x80), 2
    else return nil end
    if cp < 0x80 or (cp >= 0xA0 and cp <= 0xFF and not (turkish and (cp == 0xD0 or cp == 0xDD or cp == 0xDE or cp == 0xF0 or cp == 0xFD or cp == 0xFE))) then
      out[#out + 1] = string.char(cp)
    elseif turkish and TR[cp] then
      out[#out + 1] = string.char(TR[cp])
    else
      return nil
    end
    i = i + n
  end
  return table.concat(out)
end
local function kvKey(path) return 'DD_' .. ((path:match('[^\\/]+$') or path):gsub('[^%w]', '_')) end
local function enc(t) return (t:gsub('[%%#%[%]"\r\n]', function(ch) return string.format('%%%02X', ch:byte()) end)) end
local function dec(t) return (t:gsub('%%(%x%x)', function(h) return string.char(tonumber(h, 16)) end)) end
function io.open(path, mode)
  mode = mode or 'r'
  local f = rawOpen(path, mode)
  if f then return f end
  if path:find('[\128-\255]') then
    for _, turkish in ipairs({true, false}) do
      local p = toCp(path, turkish)
      if p then
        f = rawOpen(p, mode)
        if f then return f end
      end
    end
  end
  local key = kvKey(path)
  if mode:sub(1, 1) == 'w' then
    local buf = {}
    return {
      write = function(self, ...) for _, x in ipairs({...}) do buf[#buf + 1] = tostring(x) end end,
      close = function()
        local v = enc((table.concat(buf):gsub('^\239\187\191', '')))
        SKIN:Bang('!SetVariable', key, v)
        SKIN:Bang('!WriteKeyValue', 'Variables', key, v, V('@') .. 'Variables.inc')
      end,
    }
  end
  local v = V(key)
  if v == '' then return nil end
  local text = dec(v)
  local it = (text .. '\n'):gmatch('(.-)\n')
  return {
    lines = function() return it end,
    read = function() return it() end,
    close = function() end,
  }
end

-- ---------- finished homework: kept in Rainmeter's settings folder ----------
local doneSet = {}
local cards = {}
local prow = {}
local function donePath() return V('SETTINGSPATH') .. 'DersDefteri-yapildi.txt' end
local function hwKey(e) return e.code .. '|' .. e.t .. '|' .. e.title end
-- ---------- handed-in homework, read from Moodle's own timeline (optional key) ----------
-- The calendar link has no "submitted" flag. With the user's Moodle mobile key we also
-- read the dashboard timeline: a due event that has left it has been handed in.
local act = nil        -- ids on the timeline right now (nil = not read yet / no key)
local actFrom, actTo = 0, 0
local actSeen = {}     -- ids that were on the timeline before: id -> due time
local keyErr = nil
local function actPath() return V('SETTINGSPATH') .. 'DersDefteri-moodle.txt' end
local function loadSeen()
  local f = io.open(actPath(), 'r')
  if not f then return end
  for line in f:lines() do
    local id, t = line:match('(%d+)|(%d+)')
    if id then actSeen[id] = tonumber(t) end
  end
  f:close()
end
local function saveSeen()
  local f = io.open(actPath(), 'w')
  if not f then return end
  local old = os.time() - 120 * 86400
  for id, t in pairs(actSeen) do if t > old then f:write(id .. '|' .. t .. '\n') end end
  f:close()
end
local function isSent(e)
  if not act or not e.id or act[e.id] then return false end
  if not (actSeen[e.id] or e.act) then return false end
  return e.t >= actFrom and e.t <= actTo
end
local function isDone(e) return doneSet[hwKey(e)] ~= nil or isSent(e) end
local function loadDone()
  local f = io.open(donePath(), 'r')
  if not f then return end
  for line in f:lines() do
    line = line:gsub('^\239\187\191', ''):gsub('\r$', '')
    local t = tonumber(line:match('^[^|]*|(%d+)|'))
    if t then doneSet[line] = t end
  end
  f:close()
end
local function saveDone()
  local f = io.open(donePath(), 'w')
  if not f then set('Status', V('TxtNoSave')); return end
  f:write('\239\187\191')
  local old = os.time() - 120 * 86400
  for k, t in pairs(doneSet) do if t > old then f:write(k .. '\n') end end
  f:close()
end
local function markDone(e, on)
  if not e then return end
  if on then doneSet[hwKey(e)] = e.t else doneSet[hwKey(e)] = nil end
  saveDone()
end

-- ---------- own courses: kept in Rainmeter's settings folder, survive reinstalls ----------
local custom = {}
local hidden = {}
local function coursesPath() return V('SETTINGSPATH') .. 'DersDefteri-dersler.txt' end
local function trim(x) return (x:gsub('^%s+', ''):gsub('%s+$', '')) end

local function loadCourses()
  local f = io.open(coursesPath(), 'r')
  if not f then return end
  for line in f:lines() do
    line = trim(line:gsub('^\239\187\191', ''))
    local mark, rest = line:sub(1, 1), line:sub(2)
    if mark == '+' then
      local c, n = rest:match('^([^|]*)|?(.*)$')
      c = trim(c or '')
      if c ~= '' then custom[#custom + 1] = {code = c, name = trim(n or '')} end
    elseif mark == '-' and trim(rest) ~= '' then
      hidden[trim(rest)] = true
    end
  end
  f:close()
end

local function saveCourses()
  local f = io.open(coursesPath(), 'w')
  if not f then set('Status', V('TxtNoSave')); return end
  f:write('\239\187\191')
  for _, x in ipairs(custom) do f:write('+' .. x.code .. '|' .. x.name .. '\n') end
  for c in pairs(hidden) do f:write('-' .. c .. '\n') end
  f:close()
end

local function hasCourse(c)
  for _, x in ipairs(courses) do if x == c then return true end end
  return false
end

function Initialize()
  offset = os.time() - os.time(os.date('!*t'))
  -- after a reinstall the skin comes back pink: put the saved colour back
  -- after a reinstall the skin comes back pink and Turkish: put the saved colour and language back
  local again = false
  -- tema dosyasi: "renk|tasarim|mod" (eski kurulumlarda yalnizca "renk")
  local want = readPref(themePath())
  if want then
    local th, st, md = want:match('^(%a+)|?(%a*)|?(%a*)$')
    local cth, cst, cmd = curTheme()
    th = th or cth
    st = (st == 'sade') and 'sade' or 'pastel'
    md = (md == 'koyu') and 'koyu' or 'acik'
    if PALETTES[st .. '/' .. md .. '/' .. th] and (th ~= cth or st ~= cst or md ~= cmd) and writeTheme(th, st, md) then again = true end
  end
  local lang = readPref(langPath())
  if (lang == 'tr' or lang == 'en') and lang ~= V('Lang') and writeLang(lang) then again = true end
  if again then
    SKIN:Bang('!Refresh')
    return
  end
  loadCourses()
  loadDone()
  for _, c in ipairs(order) do if not hidden[c] then courses[#courses + 1] = c end end
  for _, x in ipairs(custom) do
    if not hidden[x.code] and not hasCourse(x.code) then courses[#courses + 1] = x.code end
    if x.name ~= '' then names[x.code] = x.name end
  end
  if V('StartView') ~= '' then
    local sv = V('StartView')
    SKIN:Bang('!WriteKeyValue', 'Variables', 'StartView', '', V('@') .. 'Variables.inc')
    restoredView = sv
    Show(sv)
  end
  local url = V('MoodleURL')
  if url == '' then
    SKIN:Bang('!DisableMeasure', 'MeasureCal')
    set('Status', V('TxtNoUrl'))
    return
  end
  -- a link copied from a web page can carry &amp; instead of &
  if url:find('&amp;', 1, true) then
    url = url:gsub('&amp;', '&')
    SKIN:Bang('!SetOption', 'MeasureCal', 'URL', url)
    SKIN:Bang('!WriteKeyValue', 'Variables', 'MoodleURL', url, V('@') .. 'Variables.inc')
  end
  -- Moodle, Canvas, Blackboard... her iCal bağlantısı olur; ama bir Moodle sayfası (ders, takvim, "dışa aktar"
  -- sayfasının kendisi) takvim bağlantısı değildir: Moodle'da yalnızca export_execute.php olur
  if not url:match('^%s*https?://') or (url:find('.php', 1, true) and not url:find('export_execute.php', 1, true)) then
    Fail('notexport')
    return
  end
  loadSeen()
  ActStart()
end

-- base address of the Moodle site, taken from the calendar link
local function siteBase()
  return V('MoodleURL'):match('^(https?://.-)/calendar/export_execute%.php')
end

local actAcc, actPage, actLast = {}, 0, 0
local actPhase = nil      -- 'kind' while asking Moodle what some calendar events are
local kindAsked = {}
keyErrMsg = ''
local function actUrl(after)
  local key = V('MoodleKey'):gsub('%s', '')
  local site = siteBase()
  if key == '' or not site then return nil end
  local from = os.time() - 7 * 86400
  return site .. '/webservice/rest/server.php?moodlewsrestformat=json'
    .. '&wsfunction=core_calendar_get_action_events_by_timesort&limitnum=50&timesortfrom=' .. from
    .. (after and ('&aftereventid=' .. after) or '') .. '&wstoken=' .. key
end

-- what the notebook saw, for finding out why something did not disappear (no key or link in it)
local function writeDiag()
  local f = io.open(V('@') .. 'tani.txt', 'w')
  if not f then return end
  local function yn(x) return x and 'E' or '-' end
  f:write('\239\187\191', os.date('%Y-%m-%d %H:%M'), '  anahtar=', V('MoodleKey') ~= '' and 'var' or 'yok',
    '  hata=', tostring(keyErr), '  zaman_cizelgesi=', act and 'okundu' or 'okunmadi',
    '  sayfa_sonu=', actTo == math.huge and 'hepsi' or os.date('%m-%d %H:%M', actTo), '\n')
  local n = 0
  if act then for _ in pairs(act) do n = n + 1 end end
  f:write('zaman cizelgesindeki id sayisi: ', n, '\n')
  if keyErr then f:write('moodle hatasi: ', keyErrMsg, '\n') end
  f:write('id | sonek | daha_once_goruldu | simdi_cizelgede | teslim_sayildi | elle | tarih | ders | baslik\n')
  local now = os.time()
  for _, e in ipairs(events) do
    if e.t > now - 3 * 86400 then
      f:write(tostring(e.id), ' | ', yn(e.act), ' | ', yn(e.id and actSeen[e.id]), ' | ', yn(act and e.id and act[e.id]),
        ' | ', yn(isSent(e)), ' | ', yn(doneSet[hwKey(e)]), ' | ', os.date('%m-%d %H:%M', e.t), ' | ', e.code, ' | ', e.title, '\n')
    end
  end
  f:close()
end

function ActStart()
  local u = actUrl()
  if not u then
    SKIN:Bang('!DisableMeasure', 'MeasureAct')
    return
  end
  actPage = 0
  actPhase = nil
  SKIN:Bang('!SetOption', 'MeasureAct', 'URL', u)
  SKIN:Bang('!EnableMeasure', 'MeasureAct')
  SKIN:Bang('!CommandMeasure', 'MeasureAct', 'Update')
end

-- Some homework has no "is due" / "closes" in its calendar title, so the notebook cannot tell it is
-- homework. Ask Moodle once what those events are: an activity deadline (assign, quiz, turnitin...)
-- that is no longer on the dashboard timeline has been handed in, like on the dashboard.
local function askKinds()
  local key = V('MoodleKey'):gsub('%s', '')
  local site = siteBase()
  if key == '' or not site or not act then return false end
  local q, k, now = {}, 0, os.time()
  for _, e in ipairs(events) do
    if e.id and not e.act and not actSeen[e.id] and not act[e.id] and not kindAsked[e.id]
      and e.t > now - 86400 and e.t >= actFrom and e.t <= actTo and k < 40 then
      q[#q + 1] = '&events%5Beventids%5D%5B' .. k .. '%5D=' .. e.id
      kindAsked[e.id] = true
      k = k + 1
    end
  end
  if k == 0 then return false end
  actPhase = 'kind'
  SKIN:Bang('!SetOption', 'MeasureAct', 'URL', site .. '/webservice/rest/server.php?moodlewsrestformat=json'
    .. '&wsfunction=core_calendar_get_calendar_events&options%5Buserevents%5D=0&options%5Bsiteevents%5D=0'
    .. '&options%5Btimestart%5D=' .. (now - 8 * 86400) .. '&options%5Btimeend%5D=' .. (now + 200 * 86400)
    .. table.concat(q) .. '&wstoken=' .. key)
  SKIN:Bang('!CommandMeasure', 'MeasureAct', 'Update')
  return true
end

local function readKinds(raw)
  -- split the answer at each event object and read its module and type
  local starts = {}
  for pos, id in raw:gmatch('(){"id":(%d+),"name":') do starts[#starts + 1] = {pos, id} end
  for i, st in ipairs(starts) do
    local chunk = raw:sub(st[1], (starts[i + 1] and starts[i + 1][1] or #raw + 1) - 1)
    local mod = chunk:match('"modulename":"([^"]*)"') or ''
    local typ = chunk:match('"eventtype":"([^"]*)"') or ''
    if mod ~= '' and (typ == 'due' or typ == 'close' or typ == 'expectcompletionon') then
      actSeen[st[2]] = os.time()
    end
  end
end

function ActRefresh()
  local raw = SKIN:GetMeasure('MeasureAct'):GetStringValue() or ''
  if actPhase == 'kind' then
    actPhase = nil
    if not raw:find('"exception"', 1, true) then readKinds(raw); saveSeen() end
    SKIN:Bang('!SetOption', 'MeasureAct', 'URL', actUrl())
    writeDiag()
    Draw()
    return
  end
  if raw:find('"exception"', 1, true) or raw:find('"errorcode"', 1, true) then
    keyErr = 'bad'; act = nil; actPage = 0
    keyErrMsg = (raw:match('"errorcode":"([^"]*)"') or '?') .. ' / ' .. (raw:match('"message":"([^"]*)"') or ''):sub(1, 160)
    writeDiag()
    Draw()
    return
  end
  if not raw:find('"events"', 1, true) then return end
  if actPage == 0 then actAcc = {}; actLast = 0 end
  local n = 0
  -- every "id" in the answer counts as still open (course ids too: an extra id only means
  -- something stays visible, never that open homework disappears)
  for id in raw:gmatch('"id":(%d+)') do actAcc[id] = true end
  for t in raw:gmatch('"timesort":(%d+)') do actLast = math.max(actLast, tonumber(t)); n = n + 1 end
  -- Moodle gives 50 at a time (attendance sessions fill pages fast): fetch the next page
  local lastid = raw:match('"lastid":(%d+)')
  if n >= 50 and lastid and actPage < 8 then
    actPage = actPage + 1
    SKIN:Bang('!SetOption', 'MeasureAct', 'URL', actUrl(lastid))
    SKIN:Bang('!CommandMeasure', 'MeasureAct', 'Update')
    return
  end
  keyErr = nil
  act = actAcc
  actFrom = os.time() - 7 * 86400 + 3600
  -- after the last page we cannot tell, so leave later ones alone
  actTo = n >= 50 and actLast or math.huge
  actPage = 0
  SKIN:Bang('!SetOption', 'MeasureAct', 'URL', actUrl())
  for _, e in ipairs(events) do
    if e.id and act[e.id] then actSeen[e.id] = e.t end
  end
  for id in pairs(act) do if not actSeen[id] then actSeen[id] = os.time() end end
  saveSeen()
  writeDiag()
  Draw()
  askKinds()
end

function ActFail()
  -- no internet: keep the last answer, nothing new to hide
  Draw()
end

function Fail(kind)
  local msg = {
    notexport = V('TxtBadLink'),
    html = V('TxtOldLink'),
    conn = V('TxtErr'),
    slow = V('TxtNoAnswer'),
  }
  err = kind
  set('Status', msg[kind] or V('TxtErr'))
  Draw()
end

local function field(b, key)
  local v = b:match('\n' .. key .. '[^:\r\n]*:([^\r\n]*)')
  if not v then return nil end
  v = (v:gsub('\\[nN]', ' '))
  v = (v:gsub('\\([,;\\])', '%1'))
  return v
end

local function parseTime(s)
  if not s then return nil end
  local y, mo, d, rest = s:match('^(%d%d%d%d)(%d%d)(%d%d)(.*)$')
  if not y then return nil end
  local h, mi, se, z = rest:match('^T(%d%d)(%d%d)(%d%d)(Z?)')
  if not h then
    return os.time({year = tonumber(y), month = tonumber(mo), day = tonumber(d), hour = 23, min = 59, sec = 0})
  end
  local t = os.time({year = tonumber(y), month = tonumber(mo), day = tonumber(d), hour = tonumber(h), min = tonumber(mi), sec = tonumber(se)})
  if z == 'Z' then t = t + offset end
  return t
end

local function code(cat)
  local c = cat:gsub('^%d%d%d%d/%d%d%d%d%-%d+%s*', '')
  c = c:gsub('%s+', ' '):gsub('^ ', ''):gsub(' $', '')
  return c
end

local OPENS = {' opens$', ' a\195\167\196\177l\196\177yor$', ' ba\197\159l\196\177yor$'}
local SUFFIX = {' closes$', ' is due$', ' due$', ' kapan\196\177yor$', ' bitiyor$', ' son teslim$'}

function Refresh()
  local raw = SKIN:GetMeasure('MeasureCal'):GetStringValue() or ''
  if not raw:find('BEGIN:VCALENDAR', 1, true) then
    if raw:lower():find('<html', 1, true) or raw:lower():find('<!doctype', 1, true) then
      Fail('html')
    elseif raw == '' then
      Fail('conn')
    else
      Fail('html')
    end
    return
  end
  err = nil
  raw = raw:gsub('\r?\n[ \t]', '')
  raw = '\n' .. raw
  events = {}
  local seen = {}
  for blk in raw:gmatch('BEGIN:VEVENT(.-)END:VEVENT') do
    local b = '\n' .. blk
    local title = field(b, 'SUMMARY') or 'Moodle'
    local t = parseTime(field(b, 'DTSTART'))
    local cat = field(b, 'CATEGORIES') or ''
    cat = cat:match('^[^,]*') or ''
    local low = title:lower()
    local skip = low:find('attendance', 1, true) or low:find('yoklama', 1, true)
    for _, p in ipairs(OPENS) do if low:find(p) then skip = true end end
    if t and not skip then
      local isAct = false
      for _, p in ipairs(SUFFIX) do
        local n2
        title, n2 = title:gsub(p, '')
        if n2 > 0 then isAct = true end
      end
      if cat == '' then
        local t2, br = title:match('^(.-)%s*%[([^%]]+)%]%s*$')
        if br then title, cat = t2, br end
      end
      local c = code(cat)
      local id = (field(b, 'UID') or ''):match('^%s*(%d+)@')
      events[#events + 1] = {title = title, t = t, code = c, id = id, act = isAct}
      if c ~= '' then seen[c] = true end
    end
  end
  table.sort(events, function(a, b) return a.t < b.t end)
  local have = {}
  for _, c in ipairs(courses) do have[c] = true end
  for c in pairs(seen) do if not have[c] and not hidden[c] then courses[#courses + 1] = c; have[c] = true end end
  lastSync = os.time()
  writeDiag()
  tries = 0
  set('Status', V('TxtSync') .. ' ' .. os.date('%H:%M'))
  Draw()
end

-- "2 gün kaldı" style, and a short big/unit pair for cards
local function left(sec)
  local late = sec < 0
  local a = math.abs(sec)
  local s
  if a < 3600 then
    s = math.max(1, math.floor(a / 60 + 0.5)) .. ' ' .. V('TxtMin')
  elseif a < 86400 then
    s = math.floor(a / 3600) .. ' ' .. V('TxtHour') .. ' ' .. math.floor((a % 3600) / 60) .. ' ' .. V('TxtMin')
  else
    s = math.floor(a / 86400) .. ' ' .. V('TxtDay') .. ' ' .. math.floor((a % 86400) / 3600) .. ' ' .. V('TxtHour')
  end
  return s .. ' ' .. (late and V('TxtLate') or V('TxtLeft'))
end
local function big(sec)
  local a = math.abs(sec)
  if a >= 86400 then return math.floor(a / 86400) .. ' ' .. V('TxtDay') end
  if a >= 3600 then return math.floor(a / 3600) .. ' ' .. V('TxtHour') end
  return math.max(1, math.floor(a / 60 + 0.5)) .. ' ' .. V('TxtMin')
end

local function upcoming(now)
  local up = {}
  for _, e in ipairs(events) do
    if e.t > now - 86400 and not isDone(e) then up[#up + 1] = e end
  end
  return up
end

local function courseIndex(c)
  for i, x in ipairs(courses) do if x == c then return i end end
  return nil
end

-- ---------- notes (one line = one note, "x " at the start = done) ----------
local function fileName(c) return (c:gsub('[^%w%.]', '_')) end
local function notesPath(c) return V('SETTINGSPATH') .. 'DersDefteri-' .. fileName(c) .. '.txt' end

local function isTemplate(line, c)
  if line == '' or line == '-' or line == '- ' then return true end
  if line:sub(1, #c) == c then return true end
  if line == 'Notlar:' or line:find('^Yap') then return true end
  return false
end

local function readLines(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local out = {}
  for line in f:lines() do
    line = line:gsub('^\239\187\191', ''):gsub('\r$', '')
    out[#out + 1] = line
  end
  f:close()
  return out
end

local function loadNotes(c)
  notes = {}
  local lines = readLines(notesPath(c))
  if not lines then
    -- move notes from the first version of the skin, if any
    lines = readLines(V('@') .. 'Notlar\\' .. fileName(c) .. '.txt') or {}
    local keep = {}
    for _, l in ipairs(lines) do
      local s = l:gsub('^%-%s*', '')
      if not isTemplate(l, c) and s ~= '' then keep[#keep + 1] = s end
    end
    lines = keep
  end
  for _, l in ipairs(lines) do
    if l ~= '' then
      local done = l:sub(1, 2) == 'x '
      notes[#notes + 1] = {text = done and l:sub(3) or l, done = done}
    end
  end
end

local function saveNotes(c)
  local f = io.open(notesPath(c), 'w')
  if not f then set('Status', V('TxtNoSave')); return end
  f:write('\239\187\191')
  for _, n in ipairs(notes) do f:write((n.done and 'x ' or '') .. n.text .. '\n') end
  f:close()
end

-- ---------- idea line ----------
local function idea(now)
  if V('MoodleURL') == '' then return V('TxtNoUrl') end
  if err then return V('Status') end
  local up = upcoming(now)
  local list = {}
  for _, e in ipairs(up) do
    if e.t < now + 3 * 86400 and #list < 3 then
      local tpl = e.t < now and V('TipLate') or V('TipNear')
      local s = tpl:gsub('{T}', function() return e.title end)
      s = s:gsub('{C}', function() return e.code end)
      s = s:gsub('{L}', function() return big(e.t - now) end)
      list[#list + 1] = s
    end
  end
  for i = 1, 8 do
    local t = V('Tip' .. i)
    if t ~= '' then list[#list + 1] = t end
  end
  local n = #list
  if n == 0 then return '' end
  return list[(tipIdx % n) + 1]
end

-- ---------- drawing ----------
local function drawHome(now)
  local up = upcoming(now)
  local late = 0
  for _, e in ipairs(up) do if e.t < now then late = late + 1 end end
  if shift > math.max(0, #up - 3) then shift = math.max(0, #up - 3) end
  local info = ''
  if late > 0 then info = late .. ' ' .. V('TxtLateN') end
  if #up > 3 then info = info .. (info ~= '' and '  \194\183  ' or '') .. (shift + 1) .. '-' .. math.min(#up, shift + 3) .. ' / ' .. #up end
  set('UpInfo', info)
  for i = 1, 3 do
    local e = up[shift + i]
    if e then
      local d = e.t - now
      local hot = d < 86400
      set('K' .. i .. 'A', '255')
      set('K' .. i .. 'B', big(d))
      set('K' .. i .. 'T', e.title)
      set('K' .. i .. 'M', (d < 0 and (V('TxtLate') .. ' \194\183 ') or '') .. e.code)
      set('K' .. i .. 'Col', hot and V('Red') or V('Berry'))
      set('K' .. i .. 'Line', hot and V('Red') or V('Line'))
      set('K' .. i .. 'Fill', hot and V('Soft') or V('Card'))
      set('K' .. i .. 'Go', tostring(courseIndex(e.code) or 0))
      set('K' .. i .. 'Tk', '\226\156\147')
      cards[i] = e
    else
      set('K' .. i .. 'A', '0')
      set('K' .. i .. 'B', ''); set('K' .. i .. 'T', (i == 1 and #up == 0) and V('TxtNone') or ''); set('K' .. i .. 'M', '')
      set('K' .. i .. 'Go', '0')
      set('K' .. i .. 'Tk', '')
      cards[i] = nil
    end
  end
  for i = 1, 8 do
    local c = courses[i]
    if c then
      local n = 0
      for _, e in ipairs(up) do if e.code == c and e.t > now then n = n + 1 end end
      set('C' .. i .. 'C', c)
      set('C' .. i .. 'N', names[c] or '')
      set('C' .. i .. 'Ct', n > 0 and tostring(n) or '')
      set('C' .. i .. 'Dot', dot(i))
      set('C' .. i .. 'A', '255')
    else
      set('C' .. i .. 'C', ''); set('C' .. i .. 'N', ''); set('C' .. i .. 'Ct', ''); set('C' .. i .. 'A', '0')
    end
  end
  local n = math.min(#courses, 8)
  for i = n + 1, 8 do SKIN:Bang('!HideMeterGroup', 'Row' .. i) end
  set('NoCourse', n == 0 and V('TxtAddFirst') or '')
  n = math.max(n, 1)
  set('FootY', tostring(330 + n * 38 + 12))
  set('PanelH', tostring(330 + n * 38 + 68))
  for i, t in ipairs(THEMES) do set('Sw' .. i .. 'A', t == V('Theme') and '255' or '0') end
  set('ModeIco', V('Mode') == 'koyu' and '\226\152\128' or '\226\152\190')
  set('Idea', idea(now))
end

local function drawCourse(now)
  local c = courses[cur] or ''
  set('CurC', c)
  set('CurN', names[c] or '')
  set('CurDot', dot(cur))
  local mine = {}
  for _, e in ipairs(events) do
    if e.code == c and e.t > now - 86400 then mine[#mine + 1] = e end
  end
  set('MdN', #mine > 0 and tostring(#mine) or '')
  for i = 1, 4 do
    local e = mine[i]
    if e then
      local d = e.t - now
      local dn = isDone(e)
      prow[i] = e
      set('P' .. i .. 'T', e.title)
      set('P' .. i .. 'Box', V('Style') == 'sade' and (dn and '\226\152\145' or '\226\152\144') or (dn and '\226\153\165' or '\226\153\161'))
      set('P' .. i .. 'Pat', dn and '.+' or '(?!)')
      set('P' .. i .. 'TCol', dn and V('Mute') or V('Ink'))
      set('P' .. i .. 'L', dn and (isSent(e) and V('TxtSent') or V('TxtDone')) or left(d))
      set('P' .. i .. 'Col', dn and V('Mute') or (d < 86400 and V('Red') or V('Berry')))
    else
      prow[i] = nil
      set('P' .. i .. 'T', (i == 1) and V('TxtNoHw') or '')
      set('P' .. i .. 'Box', '')
      set('P' .. i .. 'Pat', '(?!)')
      set('P' .. i .. 'TCol', V('Ink'))
      set('P' .. i .. 'L', '')
    end
  end
  local pages = math.max(1, math.ceil(#notes / 8))
  if npage < 1 or npage > pages then npage = pages end
  local base = (npage - 1) * 8
  for i = 1, 8 do
    local n = notes[base + i]
    if n then
      set('N' .. i .. 'T', n.text)
      set('N' .. i .. 'Box', V('Style') == 'sade' and (n.done and '\226\152\145' or '\226\152\144') or (n.done and '\226\153\165' or '\226\153\161'))
      set('N' .. i .. 'Pat', n.done and '.+' or '(?!)')
      set('N' .. i .. 'Col', n.done and V('Mute') or V('Ink'))
      set('N' .. i .. 'X', '\195\151')
    else
      set('N' .. i .. 'T', ''); set('N' .. i .. 'Box', ''); set('N' .. i .. 'X', '')
    end
  end
  set('NPage', pages > 1 and (npage .. ' / ' .. pages) or '')
  set('NPrev', npage > 1 and '\226\128\185' or '')
  set('NNext', npage < pages and '\226\128\186' or '')
  set('NoteEmpty', #notes == 0 and V('TxtNoNotes') or '')
  set('PanelH', '636')
end

local function drawSettings(now)
  local up = upcoming(now)
  if lastSync then
    set('SetSync', V('TxtLast') .. ' ' .. os.date('%d.%m %H:%M', lastSync) .. '  \194\183  ' .. #events .. ' ' .. V('TxtEvents'))
  else
    set('SetSync', V('Status'))
  end
  for i = 1, 8 do
    local c = courses[i]
    set('S' .. i, c and (c .. '   ' .. (names[c] or '')) or (i == 1 and V('TxtNoCourses') or ''))
    set('S' .. i .. 'X', c and '\195\151' or '')
  end
  if keyErr then set('KeyInfo', V('TxtKeyBad'))
  elseif V('MoodleKey') ~= '' then set('KeyInfo', V('TxtKeyOn'))
  else set('KeyInfo', V('TxtKeyHow')) end
  set('BobTxt', (tonumber(V('Bob')) or 1) > 0 and V('TxtOn') or V('TxtOff'))
  for i, t in ipairs(THEMES) do set('Sw' .. i .. 'A', t == V('Theme') and '255' or '0') end
  local sade, koyu = V('Style') == 'sade', V('Mode') == 'koyu'
  set('StPF', sade and V('Soft') or V('Pink2')); set('StPT', sade and V('Berry') or V('OnAcc'))
  set('StSF', sade and V('Pink2') or V('Soft')); set('StST', sade and V('OnAcc') or V('Berry'))
  set('MdAF', koyu and V('Soft') or V('Pink2')); set('MdAT', koyu and V('Berry') or V('OnAcc'))
  set('MdKF', koyu and V('Pink2') or V('Soft')); set('MdKT', koyu and V('OnAcc') or V('Berry'))
  local en = V('Lang') == 'en'
  set('LgTr', (en and '' or '\226\156\147 ') .. 'T\195\188rk\195\167e')
  set('LgEn', (en and '\226\156\147 ' or '') .. 'English')
  local u = curUni()
  set('UniName', u and u.name or V('TxtUniPick'))
  local steps = (u or UNI_NONE)[V('Lang') == 'en' and 'en' or 'tr']
  local lines = {}
  for n, x in ipairs(steps) do lines[n] = n .. '. ' .. x end
  set('UniHow', table.concat(lines, '\n'))
  local act = (u and u.url ~= '') and '!ShowMeter' or '!HideMeter'
  SKIN:Bang(act, 'BtnUniGoBg'); SKIN:Bang(act, 'BtnUniGo')
  SizeLabels()
  set('PanelH', '718')
end

-- ---------- okul seçimi ----------
function curUni()
  local id = V('Uni')
  for _, u in ipairs(UNIS) do if u.id == id then return u end end
  return nil
end

function drawUni()
  local id = V('Uni')
  for i = 1, #UNIS do
    local u = UNIS[i]
    set('UN' .. i, (u.id == id and '\226\156\147 ' or '') .. u.name .. '  \194\183  ' .. u.sys)
  end
  set('PanelH', tostring(160 + (#UNIS + 1) * 34))
end

function OpenUni()
  local u = curUni()
  if u and u.url ~= '' then SKIN:Bang('["' .. u.url .. '"]') end
end

function SetUni(i)
  local u = UNIS[i]
  if not u then return end
  SKIN:Bang('!SetVariable', 'Uni', u.id)
  SKIN:Bang('!WriteKeyValue', 'Variables', 'Uni', u.id, V('@') .. 'Variables.inc')
  -- sayfa kendiliğinden açılmaz: Ayarlar'da o okulun adım adım tarifi görünür, Takvimi aç isteğe bağlı
  Show('settings')
end

function Draw()
  local now = os.time()
  local up = upcoming(now)
  local badge = 0
  for _, e in ipairs(up) do if e.t < now + 3 * 86400 then badge = badge + 1 end end
  if not lastSync and not err and V('MoodleURL') ~= '' then
    set('Badge', '\226\128\166')
    set('BadgeA', '255')
  else
    set('Badge', badge > 0 and tostring(badge) or '')
    set('BadgeA', badge > 0 and '255' or '0')
  end
  drawHome(now)
  if view == 'course' then drawCourse(now) elseif view == 'settings' then drawSettings(now) elseif view == 'uni' then drawUni() end
  SKIN:Bang('!UpdateMeter', '*')
  SKIN:Bang('!Redraw')
end

function Show(v)
  -- acik defter takvim ve aliskanlik simgelerinin ustunde dursun, kapaninca masaustune donsun
  if v == 'mini' then
    if view ~= 'mini' or not zSet then SKIN:Bang('!ZPos', '-2') end
  elseif view == 'mini' or not zSet then
    SKIN:Bang('!ZPos', '1')
  end
  zSet = true
  view = v
  for _, g in ipairs({'Mini', 'Panel', 'Home', 'Course', 'Settings', 'Uni'}) do SKIN:Bang('!HideMeterGroup', g) end
  if v == 'mini' then
    SKIN:Bang('!ShowMeterGroup', 'Mini')
  else
    SKIN:Bang('!ShowMeterGroup', 'Panel')
    if v == 'home' then SKIN:Bang('!ShowMeterGroup', 'Home')
    elseif v == 'course' then SKIN:Bang('!ShowMeterGroup', 'Course')
    elseif v == 'settings' then SKIN:Bang('!ShowMeterGroup', 'Settings')
    elseif v == 'uni' then SKIN:Bang('!ShowMeterGroup', 'Uni') end
    if V('IconHide') == '1' then SKIN:Bang('!HideMeter', 'MeterBow') end
  end
  Draw()
end

function Open(i)
  if not courses[i] then return end
  cur = i
  npage = 0
  loadNotes(courses[i])
  Show('course')
end

function OpenCard(i)
  local g = tonumber(V('K' .. i .. 'Go')) or 0
  if g > 0 then Open(g) end
end

function Shift(d)
  shift = math.max(0, shift + d)
  Draw()
end

function NextTip()
  tipIdx = tipIdx + 1
  Draw()
end

function AddNote()
  local t = V('NewNote'):gsub('^%s+', ''):gsub('%s+$', '')
  if t == '' then return end
  notes[#notes + 1] = {text = t, done = false}
  npage = 0
  saveNotes(courses[cur])
  Draw()
end

local function idx(i) return (npage - 1) * 8 + i end

function ToggleNote(i)
  local n = notes[idx(i)]
  if not n then return end
  n.done = not n.done
  saveNotes(courses[cur])
  Draw()
end

function DeleteNote(i)
  if not notes[idx(i)] then return end
  table.remove(notes, idx(i))
  saveNotes(courses[cur])
  Draw()
end

function StartEdit(i)
  local n = notes[idx(i)]
  if not n then return end
  editing = idx(i)
  SKIN:Bang('!SetOption', 'MeasureEdit', 'Y', tostring(math.floor((322 + (i - 1) * 28) * ZZ() + 0.5)))
  SKIN:Bang('!SetOption', 'MeasureEdit', 'DefaultValue', n.text)
  SKIN:Bang('!UpdateMeasure', 'MeasureEdit')
  SKIN:Bang('!CommandMeasure', 'MeasureEdit', 'ExecuteBatch 1')
end

function EditNote()
  local n = notes[editing or 0]
  if not n then return end
  local t = V('EditText'):gsub('^%s+', ''):gsub('%s+$', '')
  if t == '' then table.remove(notes, editing) else n.text = t end
  editing = nil
  saveNotes(courses[cur])
  Draw()
end

function NotePage(d)
  npage = math.max(1, npage + d)
  Draw()
end

function ToggleBob()
  local b = (tonumber(V('Bob')) or 1) > 0 and '0' or '1'
  set('Bob', b)
  SKIN:Bang('!WriteKeyValue', 'Variables', 'Bob', b, V('@') .. 'Variables.inc')
  Draw()
end

function Update()
  if not started then
    started = true
    if SizeCheck() then return 0 end
    local x = tonumber(SKIN:GetVariable('WORKAREAX')) or 0
    local w = tonumber(SKIN:GetVariable('WORKAREAWIDTH')) or 1920
    local y = tonumber(SKIN:GetVariable('WORKAREAY')) or 0
    SKIN:Bang('!ZPos', '-2')
    -- surukleyerek istedigin yere koyabilirsin; ilk kurulumda bir kez sag ust koseye yerlesir
    SKIN:Bang('!Draggable', '1')
    if V('Placed') ~= '1' then
      SKIN:Bang('!Move', tostring(math.floor(x + w - 410 * ZZ())), tostring(y + 8))
      SKIN:Bang('!WriteKeyValue', 'Variables', 'Placed', '1', V('@') .. 'Variables.inc')
    end
    if restoredView then Show(restoredView) else Show('mini') end
  end
  if not lastSync and V('MoodleURL') ~= '' and err ~= 'notexport' and os.time() - loadStart > 40 then
    if tries < 3 then
      tries = tries + 1
      loadStart = os.time()
      if not err then set('Status', V('TxtSlow')) end
      SKIN:Bang('!CommandMeasure', 'MeasureCal', 'Update')
    elseif not err then
      Fail('slow')
    end
  end
  Draw()
  return 0
end

function SyncNow()
  loadStart = os.time()
  tries = 0
  if err ~= 'notexport' then err = nil end
  set('Status', V('TxtLoad'))
  SKIN:Bang('!CommandMeasure', 'MeasureCal', 'Update')
  ActStart()
  Draw()
end

function AddCourse()
  local t = trim(V('NewCourse'))
  if t == '' then return end
  local c, n = t:match('^(.-)%s*[|:%-]%s+(.+)$')
  if not c or c == '' then c, n = t, '' end
  c = trim(c):upper()
  n = trim(n or '')
  hidden[c] = nil
  local found = false
  for _, x in ipairs(custom) do if x.code == c then x.name = n ~= '' and n or x.name; found = true end end
  if not found then custom[#custom + 1] = {code = c, name = n} end
  if n ~= '' then names[c] = n end
  if not hasCourse(c) then courses[#courses + 1] = c end
  saveCourses()
  Draw()
end

function RemoveCourse(i)
  local c = courses[i]
  if not c then return end
  table.remove(courses, i)
  for k = #custom, 1, -1 do if custom[k].code == c then table.remove(custom, k) end end
  hidden[c] = true
  saveCourses()
  Draw()
end

function DoneCard(i)
  local e = cards[i]
  if not e then return end
  markDone(e, true)
  set('Status', V('TxtDoneInfo'))
  Draw()
end

function ToggleHw(i)
  local e = prow[i]
  if not e or isSent(e) then return end
  markDone(e, not isDone(e))
  Draw()
end

-- ---------- colour themes ----------
function themePath() return V('SETTINGSPATH') .. 'DersDefteri-tema.txt' end
function curTheme()
  local st = V('Style'); if st ~= 'sade' then st = 'pastel' end
  local md = V('Mode'); if md ~= 'koyu' then md = 'acik' end
  local th = V('Theme'); if th == '' then th = 'pembe' end
  return th, st, md
end
function writeTheme(th, st, md)
  local p = PALETTES[st .. '/' .. md .. '/' .. th]
  if not p then return false end
  -- Rainmeter's own bang, not io.open: Lua cannot open paths with letters like ç, ğ, ş, ö, ü
  -- (a Windows user name such as "Çağla"), so the colour would never change there
  local inc = V('@') .. 'Tema.inc'
  for k, v in pairs(p) do SKIN:Bang('!WriteKeyValue', 'Variables', k, v, inc) end
  return true
end
local function applyTheme(th, st, md)
  local f = io.open(themePath(), 'w')
  if f then f:write(th .. '|' .. st .. '|' .. md .. '\n'); f:close() end
  -- after the refresh, come back to the page the change was made on
  SKIN:Bang('!WriteKeyValue', 'Variables', 'StartView', view == 'settings' and 'settings' or 'home', V('@') .. 'Variables.inc')
  if writeTheme(th, st, md) then SKIN:Bang('!Refresh') end
end

function ToggleMode()
  local th, st, md = curTheme()
  applyTheme(th, st, md == 'koyu' and 'acik' or 'koyu')
end

function SetTheme(i)
  local th, st, md = curTheme()
  if not THEMES[i] or THEMES[i] == th then return end
  applyTheme(THEMES[i], st, md)
end

function SetStyle(v)
  local th, st, md = curTheme()
  if v ~= st then applyTheme(th, v, md) end
end

function SetMode(v)
  local th, st, md = curTheme()
  if v ~= md then applyTheme(th, st, v) end
end

-- ---------- language ----------
function readPref(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local v = (f:read('*l') or ''):gsub('^\239\187\191', ''):gsub('%s', '')
  f:close()
  return v
end
function langPath() return V('SETTINGSPATH') .. 'DersDefteri-dil.txt' end
function writeLang(code)
  SKIN:Bang('!WriteKeyValue', 'Variables', 'Lang', code, V('@') .. 'Dil.inc')
  return true
end
function SetLang(code)
  if code ~= 'tr' and code ~= 'en' then return end
  if code == V('Lang') then return end
  local f = io.open(langPath(), 'w')
  if f then f:write(code .. '\n'); f:close() end
  if writeLang(code) then SKIN:Bang('!Refresh') end
end

-- ---------- boyut (%100 / %125 / %150) ----------
-- Her boyut ayri bir .ini dosyasi (Ad.ini, Ad-125.ini, Ad-150.ini): her sey o boyutta cizildigi icin bulanmaz.
local function sizeKey()
  local s = SKIN:GetVariable('Size') or ''
  if s ~= '125' and s ~= '150' then s = '100' end
  return s
end
local function sizeFile(s)
  local base = (SKIN:GetVariable('CURRENTFILE') or ''):gsub('%-1[25][05]%.ini$', ''):gsub('%.ini$', '')
  return base .. (s == '100' and '' or '-' .. s) .. '.ini'
end
function SetSize(s, back)
  if s ~= '100' and s ~= '125' and s ~= '150' then return end
  SKIN:Bang('!WriteKeyValue', 'Variables', 'Size', s, SKIN:GetVariable('@') .. 'Variables.inc')
  if s == (SKIN:GetVariable('MySize') or '100') then return end
  if back then SKIN:Bang('!WriteKeyValue', 'Variables', 'StartView', back, SKIN:GetVariable('@') .. 'Variables.inc') end
  SKIN:Bang('!ActivateConfig', SKIN:GetVariable('CURRENTCONFIG'), sizeFile(s))
end
-- guncellemeden sonra Rainmeter %100 dosyasini acar: kayitli boyuta geri don
-- ilk kurulumda boyutu Windows ekran olcegine gore sec (sonra Ayarlar > Boyut'tan degisir)
local function autoSize()
  local d = SKIN:GetMeasure('MeasureSzDpi')
  local a = SKIN:GetMeasure('MeasureSzAware')
  if not d or not a then return '100' end
  SKIN:Bang('!UpdateMeasure', 'MeasureSzDpi')
  SKIN:Bang('!UpdateMeasure', 'MeasureSzAware')
  -- Rainmeter keskin modda degilse Windows zaten buyutuyor: %100 kalsin
  if not (a:GetStringValue() or ''):upper():find('HIGHDPIAWARE', 1, true) then return '100' end
  local dpi = tonumber(d:GetStringValue()) or d:GetValue() or 96
  if dpi >= 138 then return '150' elseif dpi >= 114 then return '125' end
  return '100'
end
function SizeCheck()
  if (SKIN:GetVariable('Size') or '') == '' then
    local s = autoSize()
    SKIN:Bang('!SetVariable', 'Size', s)
    SKIN:Bang('!WriteKeyValue', 'Variables', 'Size', s, SKIN:GetVariable('@') .. 'Variables.inc')
  end
  if sizeKey() ~= (SKIN:GetVariable('MySize') or '100') then
    SKIN:Bang('!ActivateConfig', SKIN:GetVariable('CURRENTCONFIG'), sizeFile(sizeKey()))
    return true
  end
  FixInputs()
  return false
end
-- keskin modda (yuksek DPI) Windows yazi kutusunun harflerini bir kez daha buyutuyor; boyut tam sayi olmali, kesirliyse yazi hic gorunmuyor
function FixInputs()
  local list = SKIN:GetVariable('InFonts') or ''
  if list == '' then return end
  local a = SKIN:GetMeasure('MeasureSzAware')
  local d = SKIN:GetMeasure('MeasureSzDpi')
  if not a or not d then return end
  SKIN:Bang('!UpdateMeasure', 'MeasureSzDpi')
  SKIN:Bang('!UpdateMeasure', 'MeasureSzAware')
  if not (a:GetStringValue() or ''):upper():find('HIGHDPIAWARE', 1, true) then return end
  local f = (tonumber(d:GetStringValue()) or d:GetValue() or 96) / 96
  if f <= 1.01 then return end
  for name, fs in list:gmatch('([^:|]+):([0-9.]+)') do
    SKIN:Bang('!SetOption', name, 'FontSize', tostring(math.max(6, math.floor(tonumber(fs) / f + 0.5))))
    SKIN:Bang('!UpdateMeasure', name)
  end
end
function SizeLabels()
  local k = sizeKey()
  for _, s in ipairs({'100', '125', '150'}) do
    SKIN:Bang('!SetVariable', 'Sz' .. s, (k == s and '\226\156\147 ' or '') .. '%' .. s)
  end
end
-- Lua'nin dogrudan piksel verdigi yerler icin olcek
function ZZ() return tonumber(SKIN:GetVariable('Z')) or 1 end
