"""Lua 5.1 UI smoke checks. Requires lupa (a local backups/test-runtime install works)."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backups' / 'test-runtime'))
from lupa.lua51 import LuaRuntime

lua = LuaRuntime(unpack_returned_tuples=True)
compile_lua = lua.eval('function(source, name) local f, e = loadstring(source, name); return f ~= nil, e end')
files = list((ROOT / 'PhyzLeveling').rglob('*.lua'))
for path in files:
    ok, error = compile_lua(path.read_text(encoding='utf-8-sig'), str(path))
    assert ok, error

lua.execute(r'''
local methods = {}
function NewFrame()
    return setmetatable({width=400, height=360, shown=true, scripts={}}, {__index=methods})
end
for _, name in ipairs({'SetBackdrop','SetBackdropColor','SetBackdropBorderColor','SetVertexColor',
    'SetColorTexture','SetTexCoord','EnableMouse','SetStatusBarTexture','SetStatusBarColor',
    'SetFont','SetTextColor','SetDrawLayer','SetSpacing','SetWordWrap','SetJustifyH','AddMaskTexture',
    'SetMovable','SetClampedToScreen','SetClipsChildren','RegisterEvent','ClearBackdrop'}) do
    methods[name] = function(self, ...) self[name .. 'Args'] = {...} end
end
function methods:SetPoint(...) self.pointCount=(self.pointCount or 0)+1; self.points=self.points or {}; table.insert(self.points,{...}) end
function methods:ClearBackdrop()
    self.clearCount=(self.clearCount or 0)+1
    if NotifyLayout and addon and addon.RXPFrame.scripts.OnSizeChanged then
        addon.RXPFrame.scripts.OnSizeChanged()
    end
end
function methods:ClearAllPoints() self.points={} end
function methods:SetAllPoints() end
function methods:SetSize(w,h) self.width=w; self.height=h end
function methods:SetWidth(w) self.width=w end
function methods:SetHeight(h) self.height=h end
function methods:GetWidth() return self.width end
function methods:GetHeight() return self.height end
function methods:SetParent(p) self.parent=p end
function methods:SetFrameLevel(n) self.level=n end
function methods:GetFrameLevel() return self.level or 6 end
function methods:SetText(s) self.textValue=s; if self.fontString then self.fontString.textValue=s end end
function methods:GetText() return self.textValue end
function methods:GetFontString() self.fontString=self.fontString or NewFrame(); return self.fontString end
function methods:SetTexture(s) self.texture=s end
function methods:SetNormalTexture(s) self.normal=NewFrame(); self.normal.texture=s end
function methods:SetPushedTexture(s) self.pushed=NewFrame() end
function methods:SetHighlightTexture(s) self.highlight=NewFrame() end
function methods:GetNormalTexture() return self.normal end
function methods:GetPushedTexture() return self.pushed end
function methods:GetHighlightTexture() return self.highlight end
function methods:SetThumbTexture(path) self.thumb=NewFrame(); self.thumb.texture=path end
function methods:GetThumbTexture() return self.thumb end
function methods:CreateTexture() return NewFrame() end
function methods:CreateMaskTexture() return NewFrame() end
function methods:CreateFontString() return NewFrame() end
function methods:Show() self.shown=true end
function methods:Hide() self.shown=false end
function methods:SetShown(v) self.shown=not not v end
function methods:IsShown() return self.shown end
function methods:SetAlpha(v) self.alpha=v end
function methods:SetMinMaxValues(a,b) self.minimum=a; self.maximum=b end
function methods:SetValue(v) self.value=v end
function methods:SetScript(event,fn) self.scripts[event]=fn end
function methods:GetScript(event) return self.scripts[event] end
function methods:HookScript(event,fn) self.scripts[event]=fn end
function methods:RegisterEvent(event)
    assert(self.scripts.OnEvent, 'Install event handler before registering ' .. event)
end
function CreateFrame(kind,name,parent,template)
    if ForceBasicFrame and template=='ButtonFrameTemplate' then error('Portrait template unavailable') end
    local f=NewFrame(); f.template=template; f.parent=parent
    if template=='ButtonFrameTemplate' or template=='BasicFrameTemplateWithInset' then
        f.TitleText=NewFrame(); f.portrait=NewFrame(); f.CloseButton=NewFrame()
    end
    if template=='UIPanelButtonTemplate' then f.fontString=NewFrame() end
    return f
end
function InCombatLockdown() return false end
function hooksecurefunc(object,key,callback)
    local original=assert(object[key],key)
    object[key]=function(...) original(...); callback(...) end
end
GameTooltip=NewFrame()
function GameTooltip:SetOwner() end
function GameTooltip:AddLine() end
C_Map={GetMapInfo=function() return {name='Undercity'} end}
PHYZ2CData={stepSkip={}}
addon={font='Fonts/FRIZQT__.TTF',activeTheme={name='WoW Classic'},
    colors={bottomFrameBG={0.035,0.034,0.030,0.94}}, settings={profile={guideFontSize=12}},
    v2={IsGuideWindowEnabled=function() return false end},targeting={},RXPFrame=NewFrame()}
local f=addon.RXPFrame
f.BottomFrame=NewFrame(); f.GuideName=NewFrame(); f.Footer=NewFrame(); f.CurrentStepFrame=NewFrame()
for _, panel in ipairs({f.GuideName,f.Footer}) do panel.bg=NewFrame(); panel.text=NewFrame() end
f.GuideName.icon=NewFrame(); f.GuideName.classIcon=NewFrame()
f.Footer.cog=NewFrame(); f.Footer.icon=NewFrame()
f.ScrollFrame=NewFrame(); f.ScrollFrame.ScrollBar=NewFrame()
for _, direction in ipairs({'Up','Down'}) do
    local button=NewFrame()
    for _, part in ipairs({'Normal','Pushed','Highlight','Disabled'}) do button[part]=NewFrame() end
    f.ScrollFrame.ScrollBar['Scroll' .. direction .. 'Button']=button
end
addon.arrowFrame=NewFrame(); addon.arrowFrame.texture=NewFrame(); addon.arrowFrame.text=NewFrame()
function addon.arrowFrame:UpdateVisuals() end
function f.UpdateScrollBar() end
function f.UpdateVisuals() end
function f.CurrentStepFrame.UpdateText() end
function f.BottomFrame.UpdateFrame() end
function f.BottomFrame:StepScroll(n) addon.scrolled=n end
function addon.SetupGuideWindow() end
function addon.SetupArrow() end
function addon.UpdateItemFrame() end
function addon.OnInitialize() end
function addon.RenderFrame() end
function addon.UpdateGuideFontSize() end
progressIndex=9
function addon.SetStep(n) addon.changedStep=n; progressIndex=n end
function addon.GetGuideProgress() return progressIndex end
function addon.settings:InitializeDatabase() end
function addon.settings.ToggleActive() addon.toggled=true end
function addon.targeting:CreateTargetFrame() end
function addon.targeting:UpdateTargetFrame() end
addon.currentGuide={steps={}}
for i=1,20 do addon.currentGuide.steps[i]={index=i} end
local pending={}
C_Timer={After=function(_,fn) pending[#pending+1]=fn end}
function PendingTimers() return #pending end
function RunPendingTimers()
    local batch=pending; pending={}
    for _, fn in ipairs(batch) do fn() end
end
''')
lua.execute("assert(loadstring(...))('PhyzLeveling', addon)", (ROOT / 'PhyzLeveling' / 'PhyzUI.lua').read_text(encoding='utf-8'))
lua.execute(r'''
-- Quest checker loads after PhyzUI, before the addon's initialization event.
addon.questCheckButton=NewFrame()
addon.settings:InitializeDatabase()
addon.SetupGuideWindow()
assert(addon.RXPFrame.phyzProgress.label.textValue=='ROUTE 9 / 20')
assert(addon.RXPFrame.phyzProgress.value==8)
assert(addon.RXPFrame.phyzChrome.template=='ButtonFrameTemplate')
assert(addon.RXPFrame.phyzChrome.TitleText.textValue=='Phyz Leveling')
assert(addon.RXPFrame.phyzChrome.portrait.texture=='Interface/Icons/INV_Misc_ScrollUnrolled01')
ForceBasicFrame=true
addon.RXPFrame.phyzChrome=nil
addon.SetupGuideWindow()
assert(addon.RXPFrame.phyzChrome.template=='BasicFrameTemplateWithInset')
ForceBasicFrame=false
assert(addon.RXPFrame.ScrollFrame.ScrollBar.thumb.texture=='Interface/Buttons/UI-ScrollBar-Knob')
addon.SetupArrow()
assert(addon.arrowFrame.texture.texture=='Interface/Minimap/MinimapArrow')
assert(addon.arrowFrame.scripts.OnUpdate==nil, 'Arrow skin must not replace navigation callbacks')
assert(addon.RXPFrame.Footer.cog.phyzLabel.textValue=='')
assert(addon.RXPFrame.Footer.cog.phyzNative.phyzIcon.texture=='Interface/Icons/Trade_Engineering')
assert(addon.questCheckButton.phyzLabel.textValue=='')
assert(addon.questCheckButton.phyzNative.phyzIcon.texture=='Interface/Buttons/UI-CheckBox-Check')
addon.OpenBagQuestCleanup=function() addon.bagReviewOpened=true end
addon.RXPFrame.phyzBagCleanupButton.scripts.OnClick()
assert(addon.bagReviewOpened, 'Footer bag button must open quest item review')
assert(not addon.RXPFrame.Footer.text.shown)
assert(addon.phyzCurrentButton.phyzNative.template=='UIPanelButtonTemplate')
assert(not addon.phyzCurrentButton.shown, 'Original icon must be hidden behind native replacement')
addon.phyzCurrentButton.phyzNative.scripts.OnClick()
assert(addon.scrolled==9 and addon.changedStep==nil, 'My step must not change progress')
addon.RXPFrame.phyzClose.scripts.OnClick()
assert(addon.RXPFrame.phyzMinimized and not addon.RXPFrame.shown)
assert(addon.RXPFrame.phyzMinimizedBar.shown and not addon.toggled)
addon.RXPFrame.phyzMinimizedBar.scripts.OnClick()
assert(not addon.RXPFrame.phyzMinimized and addon.RXPFrame.shown)
assert(not addon.RXPFrame.phyzMinimizedBar.shown)
assert(addon.questCheckButton.phyzLabel.SetFontArgs[2]==10)
for _, width in ipairs({220,400,640}) do
    addon.RXPFrame.width=width
    addon.RXPFrame.scripts.OnSizeChanged()
    RunPendingTimers()
    local button=addon.questCheckButton.phyzNative
    assert(button.points[1][4]+button.width <= width-18, 'Footer buttons overflow')
    local settings=addon.RXPFrame.Footer.cog.phyzNative
    local bags=addon.RXPFrame.phyzBagCleanupButton
    local current=addon.phyzCurrentButton.phyzNative
    assert(bags.points[1][4]>=settings.width+6)
    assert(current.points[1][4]>=bags.points[1][4]+bags.width+6, 'Bag button must not overlap adjacent controls')
    assert(current.points[1][4]+current.width<=width-36, 'View toggle must stay inside footer')
    local check=addon.questCheckButton.phyzNative
    assert(check.points[1][4]>=bags.points[1][4]+bags.width+6)
    assert(current.points[1][4]>=check.points[1][4]+check.width+6)
end
-- Regression: resize bursts schedule only one layout; layout-triggered callbacks
-- cannot recursively enter layout or schedule a perpetual chain of work.
for i=1,20 do addon.RXPFrame.scripts.OnSizeChanged() end
assert(PendingTimers()==1)
NotifyLayout=true
RunPendingTimers()
assert(PendingTimers()==0, 'Layout re-entry must not schedule another resize')
local before=addon.RXPFrame.clearCount
for i=10,20 do addon.SetStep(i) end
assert(addon.RXPFrame.clearCount==before, 'Advancing steps must not rebuild window chrome')
assert(addon.RXPFrame.phyzProgress.label.textValue=='ROUTE 20 / 20')
NotifyLayout=false
progressIndex=9
local row=NewFrame(); row.text=NewFrame(); row.step={index=8,completed=true,elements={}}
assert(addon.FormatGuideRow(row,'|cFF00FF00Talk to NPC|r'):find('|cFF888888',1,true))
assert(not addon.FormatGuideRow(row,'|cFF00FF00Talk to NPC|r'):find('FF00FF00',1,true))
-- Dock existing secure target buttons without changing their click action.
addon.settings.profile.enableTargetFrame=true
local target=NewFrame(); target.title=NewFrame(); target.title.text=NewFrame()
local secure=NewFrame(); secure.targetData={name='Innkeeper Shay'}
secure.attributes={type='macro',macrotext='/targetexact Innkeeper Shay'}
target.friendlyTargetButtons={secure}; target.enemyTargetButtons={}
addon.targeting.activeTargetFrame=target
addon.DockActiveTargets()
assert(target.parent==addon.RXPFrame.phyzTargetPanel)
assert(secure.width==26 and secure.attributes.macrotext=='/targetexact Innkeeper Shay')
assert(addon.RXPFrame.phyzTargetPanel.caption.textValue=='Innkeeper Shay')
local parent=target.parent
InCombatLockdown=function() return true end
addon.RXPFrame.phyzTargetPanel=nil
addon.DockActiveTargets()
assert(target.parent==parent and addon.RXPFrame.phyzTargetPanel==nil, 'Do not reparent secure targets in combat')
InCombatLockdown=function() return false end
-- Inline item layout preserves the original secure action and item identity.
local item=NewFrame(); item.itemId=123; item.attributes={type1='item',item='item:123'}
local itemRow=NewFrame(); itemRow.text=NewFrame(); itemRow.step={index=9,active=true,activeItems={[123]=true}}
addon.RXPFrame.ScrollChild={framePool={[9]=itemRow}}
addon.RXPFrame.activeSteps={itemRow.step}
addon.activeItemFrame=NewFrame(); addon.activeItemFrame.buttonList={item}
addon.DockActiveItems()
assert(item.parent==addon.RXPFrame.phyzItemClip and itemRow.phyzInlineItems==1)
assert(item.attributes.item=='item:123' and item.width==28)
assert(addon.activeItemFrame.alpha==0)
assert(addon.activeItemFrame.EnableMouseArgs[1]==false)
local anchors=item.pointCount
addon.updateBottomFrame=false
addon.DockActiveItems()
assert(item.pointCount==anchors and not addon.updateBottomFrame, 'Unchanged docking must not redraw or reanchor')
addon.SetGuideRowText(itemRow, 'Use item')
local anchors=itemRow.text.pointCount
local clears=itemRow.clearCount
addon.SetGuideRowText(itemRow, 'Use item')
assert(itemRow.text.pointCount==anchors and itemRow.clearCount==clears)
''')

# Run the actual guide-list layout function against a long guide, rather than
# duplicating its algorithm in the test. Native anchor walks must stay shallow.
source = (ROOT / 'PhyzLeveling' / 'GuideWindow.lua').read_text(encoding='utf-8')
layout = re.search(r'local function LayoutGuideRows\(\).*?^end', source, re.M | re.S)[0]
factory = lua.execute('return function(ScrollChild, ScrollFrame, stepPos)\n' + layout + '\nreturn LayoutGuideRows end')
lua.globals().layout_factory = factory
lua.execute(r'''
addon.settings.profile.phyzFocusMode=false
local container, viewport, positions=NewFrame(),NewFrame(),{}
viewport.height=180
container.framePool={}
for i=1,209 do
    local row=NewFrame(); row.height=40+(i%4)*12
    container.framePool[i]=row
end
local layout=layout_factory(container,viewport,positions)
layout()
for i,row in ipairs(container.framePool) do
    assert(#row.points==2 and row.points[1][2]==container and row.points[2][2]==container,
        'Every guide row must anchor to the container, never a previous row')
end
local anchorCount=container.framePool[55].pointCount
layout()
assert(container.framePool[55].pointCount==anchorCount, 'Unchanged rows must not be reanchored')
local before=container.framePool[55].points[1][5]
container.framePool[46].height=container.framePool[46].height+30
layout()
assert(container.framePool[55].points[1][5]==before-30, 'Later row positions must follow changed heights')
container.framePool[46].phyzRowHidden=true
layout()
assert(container.framePool[47].points[1][5]==container.framePool[46].points[1][5], 'Hidden rows take no space')
assert(container.height==positions[0]+viewport.height, 'Keep space to align the final step')
local visits=0
local function walk(frame)
    visits=visits+1; assert(visits<20, 'Native anchor walk grows with step number')
    for _,point in ipairs(frame.points or {}) do walk(point[2]) end
end
walk(container.framePool[55])
assert(visits==3)
''')
print(f'Lua 5.1 syntax: {len(files)} files passed; UI lifecycle, progress, controls, widths and completed colours passed.')
print('Long-guide regression: 209 flat-anchored rows; step 46/55 reflow, hidden rows and final-step spacing passed.')

# Exercise the actual scroll method with deliberately stale screen coordinates.
scroll = re.search(r'function BottomFrame:StepScroll\(n\).*?^end', source, re.M | re.S)[0]
lua.globals().scroll_factory = lua.execute('return function(addon, BottomFrame, ScrollChild, ScrollFrame, IsFrameShown)\n' + scroll + '\nreturn BottomFrame end')
lua.execute(r'''
local container, viewport, bottom=NewFrame(),NewFrame(),NewFrame()
container.height=20000; viewport.height=300; viewport.ScrollBar=NewFrame()
local row=NewFrame(); row.phyzRowY=12345
-- Screen coordinates intentionally disagree with the new calculated layout.
function container:GetTop() return 100 end
function row:GetTop() return -11000 end
container.framePool={[105]=row}
local engine={currentGuide={steps={[105]={index=105}}},v2={}}
function engine.GetGuideProgress() return 105 end
function engine.v2:IsGuideWindowEnabled() return false end
scroll_factory(engine,bottom,container,viewport,function() return true end)
bottom:StepScroll(102)
assert(viewport.ScrollBar.value==12345, 'Scroll must use current row layout, not stale screen coordinates')
row.phyzRowY=13000
bottom:StepScroll()
assert(viewport.ScrollBar.value==13000, 'Repeated clicks must follow changed wrapping')
assert(engine.GetGuideProgress()==105, 'Scrolling must preserve progress')
''')
print('Current-step scrolling: stale screen coordinates and changed row offsets passed.')

lua.execute(r'''
-- Main sequence 105 with unfinished sticky steps 102-104: the displayed
-- current step must follow the earliest active task, not the main counter.
progressIndex=105
for i=21,126 do addon.currentGuide.steps[i]={index=i} end
local travel={index=102,active=true,sticky=true,elements={}}
local rare={index=103,active=true,sticky=true,elements={}}
local completed={index=101,active=true,sticky=true,completed=true}
addon.RXPFrame.activeSteps={rare,completed,travel}
assert(addon.GetCurrentGuideStep()==105)
addon.phyzCurrentButton.phyzNative.scripts.OnClick()
assert(addon.scrolled==105 and progressIndex==105, 'View toggle must preserve the main route progress')
addon.SetStep(105)
assert(addon.RXPFrame.phyzProgress.label.textValue=='ROUTE 105 / 126')
local row=NewFrame(); row.text=NewFrame(); row.step=travel
addon.FormatGuideRow(row,'Travel')
assert(row.phyzStyleState=='future')
travel.completed=true
assert(addon.GetCurrentGuideStep()==105)
PHYZ2CData.stepSkip[103]=true
assert(addon.GetCurrentGuideStep()==105)
PHYZ2CData.stepSkip[103]=nil
addon.RXPFrame.activeSteps={}
''')
print('Concurrent-task regression: earlier task 102 does not replace route 105; completion and skipped tasks passed.')

# Execute the real home handler; reject any attempts to dismiss or synthesize
# confirmation, then verify completion only after server acknowledgement.
home_source = (ROOT / 'PhyzLeveling' / 'functions.lua').read_text(encoding='utf-8')
home = re.search(r'function addon.functions.home\(self, \.\.\.\).*?^end', home_source, re.M | re.S)[0]
lua.execute('addon.functions={}\n' + home)
lua.execute(r'''
function IsShiftKeyDown() return shiftHeld end
function GetBindLocation() return bindLocation or 'Orgrimmar' end
function GossipGetOptions() return {{type='binder'}} end
local selections=0
function addon.SelectGossipType(kind) assert(kind=='binder'); selections=selections+1 end
function addon.SetElementComplete(frame) frame.element.completed=true end
local function forbidden() error('Home automation must preserve native confirmation') end
C_PlayerInteractionManager={ConfirmationInteraction=forbidden,ClearInteraction=forbidden}
ConfirmBinder=forbidden
StaticPopup1={Hide=forbidden}
local frame=NewFrame(); frame.element={step={active=true},location='Camp Taurajo'}
addon.settings.profile.enableBindAutomation=true
addon.functions.home(frame,'GOSSIP_SHOW')
assert(selections==1 and not frame.element.completed)
addon.functions.home(frame,'CONFIRM_BINDER')
assert(not frame.element.completed and not frame.scripts.OnUpdate)
addon.functions.home(frame)
assert(selections==1, 'Do not reselect gossip while confirmation is open')
-- Reopening after cancellation permits another attempt.
addon.functions.home(frame,'GOSSIP_SHOW')
assert(selections==2)
addon.functions.home(frame,'CONFIRM_BINDER')
addon.functions.home(frame,'HEARTHSTONE_BOUND')
assert(frame.element.completed)
frame.element.completed=nil; frame.element.confirm=false
addon.settings.profile.enableBindAutomation=false
addon.functions.home(frame,'GOSSIP_SHOW')
assert(selections==2)
addon.functions.home(frame,'HEARTHSTONE_BOUND')
assert(frame.element.completed, 'Manual binds must still complete the guide step')
frame.element.completed=nil; shiftHeld=true
addon.settings.profile.enableBindAutomation=true
bindLocation='Camp Taurajo'
addon.functions.home(frame)
assert(frame.element.completed, 'Existing bind location must be recognized with Shift held')
shiftHeld=false
''')
print('Inn binding: native confirmation preserved; cancellation/retry and manual completion passed.')

# Load the actual completion helpers and exercise persistent manual overrides.
lua.execute("assert(loadstring(...))('PhyzLeveling', addon)", (ROOT / 'PhyzLeveling' / 'PhyzQuestCheck.lua').read_text(encoding='utf-8'))
lua.execute(r'''
local guide={key='manual-test',steps={}}
for i=1,65 do guide.steps[i]={index=i,stepId='manual-'..i,elements={}} end
addon.currentGuide=guide
progressIndex=65
local step=guide.steps[59]; step.sticky=true; step.active=true
step.elements={{tag='deathskip',completed=false}}
addon.RXPFrame.activeSteps={step,guide.steps[65]}
addon.SetManualStepCompletion(59,true)
assert(addon.IsManuallyCompletedStep(step) and addon.IsQuestCheckedStep(step))
assert(PHYZ2CData.stepSkip[59] and addon.GetCurrentGuideStep()==65)
-- Simulate a reload/switch clearing transient flags, retaining SavedVariables.
step.completed=nil; PHYZ2CData.stepSkip={}
assert(addon.IsQuestCheckedStep(step), 'Manual completion must survive transient state resets')
step.stepId='different-step'
assert(not addon.IsManuallyCompletedStep(step), 'Different instructions must not inherit the mark')
step.stepId='manual-59'
addon.SetManualStepCompletion(59,false)
assert(not addon.IsQuestCheckedStep(step) and not PHYZ2CData.stepSkip[59])
assert(not step.elements[1].completed and addon.GetCurrentGuideStep()==65)
step.sticky=false; step.active=nil
addon.SetManualStepCompletion(59,false)
assert(progressIndex==59, 'Reopening an ordinary step must return to it')
addon.SetManualStepCompletion(59,true)
assert(progressIndex==60, 'Completing an ordinary current step must advance')
local other={key='other-guide',steps=guide.steps}
assert(not addon.IsManuallyCompletedStep(step,other), 'Marks must stay scoped to their guide')
''')
lua.execute(r'''
-- A stale engine counter must not make My step return to a saved manual mark.
local guide=addon.currentGuide
addon.RXPFrame.activeSteps={}
progressIndex=59
addon.SetManualStepCompletion(59,true)
addon.SetManualStepCompletion(60,true)
progressIndex=59 -- engine progress restored before its next update
assert(addon.GetCurrentGuideStep()==61)
addon.phyzCurrentButton.phyzNative.scripts.OnClick()
assert(addon.scrolled==61 and progressIndex==59)
-- Earlier unfinished concurrent tasks still take priority.
local prior=guide.steps[58]; prior.active=true; prior.sticky=true
addon.RXPFrame.activeSteps={prior}
assert(addon.GetCurrentGuideStep()==61)
prior.completed=true
assert(addon.GetCurrentGuideStep()==61)
-- Undo must make the earlier ordinary step selectable again.
addon.SetManualStepCompletion(59,false)
assert(addon.GetCurrentGuideStep()==59)
addon.RXPFrame.activeSteps={}
''')
print('My step regression: consecutive manual completions, stale progress, earlier tasks and undo passed.')
lua.execute(r'''
-- Screenshot regression: engine at 60, hidden background step 55 still active,
-- visible 56-58 completed. Selecting 55 makes StepScroll reject the target.
local guide=addon.currentGuide
progressIndex=60
local hidden=guide.steps[55]; hidden.active=true; hidden.hidewindow=true
addon.RXPFrame.activeSteps={hidden,guide.steps[60]}
PHYZ2CData.phyzManualCompleted[guide.key][60]=nil
PHYZ2CData.stepSkip[60]=nil; guide.steps[60].completed=nil
for i=56,58 do PHYZ2CData.stepSkip[i]=true end
assert(addon.GetCurrentGuideStep()==60, 'Hidden active step 55 must not override current step 60')
addon.phyzCurrentButton.phyzNative.scripts.OnClick()
assert(addon.scrolled==60)
-- The rendered hidden-row flag must also exclude level/conditional gates.
hidden.hidewindow=nil
local row=NewFrame(); row.step=hidden; row.phyzRowHidden=true
addon.RXPFrame.ScrollChild={framePool={[55]=row}}
assert(addon.GetCurrentGuideStep()==60)
row.phyzRowHidden=false
assert(addon.GetCurrentGuideStep()==60, 'Concurrent tasks must not override the route step')
hidden.hidewindow=true; progressIndex=55
assert(addon.GetCurrentGuideStep()==59, 'Forward selection must skip hidden and completed rows')
addon.RXPFrame.activeSteps={}
''')
print('Hidden-step regression: background step 55, completed 56-58 and visible step 60 passed.')
menu = re.search(r'RXPFrame.bottomMenu = \{.*?^\}', source, re.M | re.S)[0]
lua.execute('local RXPFrame=addon.RXPFrame; local L=function(s) return s end\n' + menu)
lua.execute(r'''
local menu=addon.RXPFrame.bottomMenu
local calls={}
addon.SetManualStepCompletion=function(index,value) calls[#calls+1]={index,value} end
for _, entry in ipairs(menu) do
    if entry.phyzCompletion then entry.arg1=59; entry.func(NewFrame(),entry.arg1) end
end
assert(#calls==2 and calls[1][1]==59 and calls[1][2]==true and calls[2][2]==false,
    'Context menu actions must address the clicked step and support both states')
''')
print('Manual completion: sticky tasks, undo, persistent marks, guide scoping and context menu actions passed.')

# Quest-item cleanup: exercise real scanning, classification, confirmation and
# deletion validation with a bag that changes between review and confirmation.
lua.execute(r'''
NUM_BAG_SLOTS=0
C_TooltipInfo={GetBagItem=function(_,slot)
 return {lines=slot==4 and {{leftText='[36] Rumors for Kravel (Complete)'}} or {}}
end}
C_QuestLog={GetNumQuestLogEntries=function() return 1 end,
 GetInfo=function() return {title='Rumors for Kravel',isComplete=true,isHeader=false} end}
DELETE='Delete'; CANCEL='Cancel'; StaticPopupDialogs={}
cleanupAddon={currentGuide={steps={{index=1,elements={{tag='collect',id=300}}}}}}
function cleanupAddon.GetGuideProgress() return 1 end
function cleanupAddon.IsOnQuest(id) return id==201 end
function cleanupAddon.IsQuestTurnedIn(id) return id==200 end
cleanupSlots={
 {id=100,count=2,quest=200}, {id=200,count=1,quest=201},
 {id=300,count=1}, {id=400,count=1}, {id=500,count=1},
 {id=600,count=1,locked=true}, {id=700,count=1}, {id=800,count=1},
}
function ItemInfo(id)
 local name=id~=700 and ('Item '..id) or nil
 return name,'item:'..id,1,1,1,'','',20,'',123,0,id==500 and 0 or 12
end
C_Item={GetItemInfo=ItemInfo,RequestLoadItemDataByID=function() end}
C_Container={
 GetContainerNumSlots=function() return #cleanupSlots end,
 GetContainerItemID=function(_,s) return cleanupSlots[s] and cleanupSlots[s].id end,
 GetContainerItemInfo=function(_,s)
  local v=cleanupSlots[s]
  return v and {stackCount=v.count,isLocked=v.locked,hyperlink='item:'..v.id,iconFileID=123}
 end,
 GetContainerItemQuestInfo=function(_,s) local v=cleanupSlots[s]; return {questID=v and v.quest} end,
 PickupContainerItem=function(_,s) pickupCount=(pickupCount or 0)+1; cursorID=cleanupSlots[s].id; pickedSlot=s end,
}
function GetCursorInfo() if cursorID then return 'item',cursorID end end
function ClearCursor() cursorID=nil end
function DeleteCursorItem() deleted=(deleted or 0)+1; cleanupSlots[pickedSlot]=nil; cursorID=nil end
function StaticPopup_Show(which,text,_,data) pendingPopup={which=which,text=text,data=data} end
local methods=getmetatable(NewFrame()).__index
function methods:RegisterForDrag() end
function methods:SetFrameStrata() end
function methods:SetEnabled(v) self.enabled=v end
function methods:StartMoving() end
function methods:StopMovingOrSizing() end
''')
lua.execute("assert(loadstring(...))('PhyzLeveling', cleanupAddon)", (ROOT / 'PhyzLeveling' / 'PhyzBagCleanup.lua').read_text(encoding='utf-8'))
lua.execute(r'''
local found=cleanupAddon.ScanBagQuestItems()
assert(#found==1 and found[1].id==100 and not pickupCount, 'List must contain only confirmed turned-in, unprotected quest items')
PHYZ2CData.discardPile={[800]=true}
assert(#cleanupAddon.ScanBagQuestItems()==1, 'Disposal marks without a confirmed hand-in must not enter the list')
assert(not cleanupAddon.DeleteReviewedQuestItem(cleanupAddon.ClassifyBagQuestItem(0,8)), 'Disposal marks alone must not allow deletion')
PHYZ2CData.discardPile={}
assert(cleanupAddon.ClassifyBagQuestItem(0,1).priority==1)
assert(cleanupAddon.ClassifyBagQuestItem(0,2).blocked, 'Active quest must protect its item')
assert(cleanupAddon.ClassifyBagQuestItem(0,3).blocked, 'Upcoming guide collect must protect its item')
assert(cleanupAddon.ClassifyBagQuestItem(0,4).blocked, 'Ready-to-turn-in tooltip matches must protect items without quest IDs')
assert(cleanupAddon.ClassifyBagQuestItem(0,8).blocked, 'Unknown quest items must never offer deletion')
assert(not cleanupAddon.DeleteReviewedQuestItem(cleanupAddon.ClassifyBagQuestItem(0,4)), 'A completed quest still in the log must not permit deletion')
assert(cleanupAddon.ClassifyBagQuestItem(0,6).blocked)
assert(cleanupAddon.ClassifyBagQuestItem(0,7).blocked, 'Uncached item data must block deletion')
local selected=cleanupAddon.ClassifyBagQuestItem(0,1)
cleanupSlots[1].id=900
assert(not cleanupAddon.DeleteReviewedQuestItem(selected) and not pickupCount, 'Moved/replaced items must not be picked up')
cleanupSlots[1].id=100; cleanupSlots[1].count=3
assert(not cleanupAddon.DeleteReviewedQuestItem(selected) and not pickupCount, 'Changed stacks require new review')
cleanupSlots[1].count=2
cleanupSlots[1].quest=201
assert(not cleanupAddon.DeleteReviewedQuestItem(selected) and not pickupCount, 'New active quest must be rechecked')
cleanupSlots[1].quest=200
cursorID=999
assert(not cleanupAddon.DeleteReviewedQuestItem(selected) and not pickupCount)
cursorID=nil
InCombatLockdown=function() return true end
assert(not cleanupAddon.DeleteReviewedQuestItem(selected) and not pickupCount)
InCombatLockdown=function() return false end
for i=9,15 do cleanupSlots[i]={id=900+i,count=1,quest=200} end
cleanupAddon.OpenBagQuestCleanup()
local f=cleanupAddon.bagCleanupFrame
assert(f.shown and not pickupCount, 'Opening review must never delete')
assert(f.rows[1].item.id==100 and f.rows[1].delete.enabled)
f.next.scripts.OnClick(); assert(f.page==2)
f.prev.scripts.OnClick(); assert(f.page==1)
f.rows[1].delete.scripts.OnClick()
assert(pendingPopup and not pickupCount, 'Delete must open confirmation first')
StaticPopupDialogs.PHYZ_DELETE_QUEST_ITEM.OnAccept(nil,pendingPopup.data)
assert(deleted==1 and pickupCount==1 and not cursorID)
''')
# Legacy container API tuple compatibility (Forever/Classic fallback).
lua.execute(r'''
C_Container=nil; C_Item=nil
GetItemInfo=ItemInfo
GetContainerNumSlots=function() return 1 end
GetContainerItemID=function() return 100 end
GetContainerItemInfo=function() return 123,2,false,1,false,false,'item:100' end
GetContainerItemQuestInfo=function() return true,200,false end
PickupContainerItem=function() error('Legacy scan must not pick up items') end
''')
lua.execute("assert(loadstring(...))('PhyzLeveling', cleanupAddon)", (ROOT / 'PhyzLeveling' / 'PhyzBagCleanup.lua').read_text(encoding='utf-8'))
lua.execute("local item=cleanupAddon.ScanBagQuestItems()[1]; assert(item.id==100 and item.count==2 and item.priority==1)")
print('Bag cleanup: modern/legacy scans, protection, paging, explicit confirmation and stale-item deletion checks passed.')

lua.execute(r'''
-- Legacy tooltip + quest log path must protect the same ready-to-hand-in item.
C_TooltipInfo=nil; C_QuestLog=nil
GetNumQuestLogEntries=function() return 1 end
GetQuestLogTitle=function() return 'Rumors for Kravel',36,0,false,false,1 end
local methods=getmetatable(NewFrame()).__index
function methods:SetOwner() end
function methods:ClearLines() end
function methods:SetBagItem() end
function methods:NumLines() return 1 end
PhyzCleanupScanTooltipTextLeft1=NewFrame()
PhyzCleanupScanTooltipTextLeft1:SetText('[36] Rumors for Kravel (Complete)')
local item=cleanupAddon.ClassifyBagQuestItem(0,1)
assert(item.blocked and item.reason:find('still in your log',1,true), 'Legacy completed-quest tooltips must protect hand-in items')
assert(#cleanupAddon.ScanBagQuestItems()==0, 'Ready-to-hand-in items must be absent from the cleanup list')
''')
print('Quest item protection: modern and legacy completed-quest tooltip matches and unverified deletion blocking passed.')

# Active-task presentation: real row layout, flat anchors, main route first,
# concurrent tasks included, completed/future rows excluded without click boxes.
lua.execute(r'''
PHYZ2CData.stepSkip={}; PHYZ2CData.phyzManualCompleted={}
addon.currentGuide={key='focus-test',steps={}}
addon.settings.profile.phyzFocusMode=true
progressIndex=46
local container,viewport,positions=NewFrame(),NewFrame(),{}
viewport.height=240; container.framePool={}
for i=1,68 do
 local step={index=i,elements={}}
 local row=NewFrame(); row.step=step; row.index=i; row.height=60; row.text=NewFrame()
 addon.currentGuide.steps[i]=step; container.framePool[i]=row
end
local steps=addon.currentGuide.steps
steps[32].active=true; steps[32].sticky=true
steps[33].active=true; steps[33].completed=true
steps[34].active=true; steps[34].sticky=true
steps[46].active=true
addon.RXPFrame.activeSteps={steps[32],steps[33],steps[34],steps[46]}
addon.RXPFrame.ScrollChild=container
assert(addon.GetCurrentGuideStep()==46, 'Along-the-way task 32 must not replace route 46')
local layout=layout_factory(container,viewport,positions)
layout()
assert(container.framePool[46].phyzRowY==3)
assert(container.framePool[32].phyzRowY==66 and container.framePool[34].phyzRowY==129)
assert(container.framePool[33].alpha==0 and container.framePool[47].alpha==0)
assert(container.framePool[47].EnableMouseArgs[1]==false, 'Excluded rows must not intercept clicks')
assert(container.height==240, 'Short active view must not add an empty scrollable viewport')
local anchors=container.framePool[46].pointCount
layout()
assert(container.framePool[46].pointCount==anchors, 'Unchanged active rows must keep their anchors')
assert(addon.FormatGuideRow(container.framePool[46],'Main instruction'):find('Do now - Step 46',1,true))
assert(addon.FormatGuideRow(container.framePool[32],'Kill roaming boss'):find('Along the way - Step 32',1,true))
addon.settings.profile.phyzFocusMode=false
layout()
assert(container.framePool[32].phyzRowY < container.framePool[46].phyzRowY)
assert(container.framePool[47].alpha==1 and container.framePool[47].EnableMouseArgs[1])
assert(addon.FormatGuideRow(container.framePool[47],'Later instruction'):find('Upcoming - Step 47',1,true))
-- The view button preserves progress and restores the height saved for each mode.
addon.RXPFrame.height=570
addon.phyzCurrentButton.phyzNative.scripts.OnClick()
assert(addon.settings.profile.phyzFocusMode and addon.settings.profile.phyzOverviewHeight==570)
addon.RXPFrame.height=390
addon.phyzCurrentButton.phyzNative.scripts.OnClick()
assert(not addon.settings.profile.phyzFocusMode and addon.RXPFrame.height==570)
addon.phyzCurrentButton.phyzNative.scripts.OnClick()
assert(addon.RXPFrame.height==390 and progressIndex==46)
addon.targeting.activeTargetFrame=nil
addon.DockActiveTargets()
assert(not addon.RXPFrame.phyzTargetPanel.shown, 'Empty target section must not waste space')
addon.RXPFrame.phyzFocusRoute=45
addon.RXPFrame.BottomFrame.UpdateFrame()
assert(addon.scrolled==46 and addon.RXPFrame.phyzFocusRoute==46)
addon.scrolled=32
addon.RXPFrame.BottomFrame.UpdateFrame()
assert(addon.scrolled==32, 'Routine objective updates must not snap users away from along-the-way tasks')
''')
print('Active tasks: route 46 first, alongside 32/34, full overview, excluded hitboxes and per-view heights passed.')

# Execute real timer positioning against the native footer and target docking.
timer_source = (ROOT / 'PhyzLeveling' / 'Timers.lua').read_text(encoding='utf-8')
sort_timers = re.search(r'function addon:SortTimers\(\).*?^end', timer_source, re.M | re.S)[0]
lua.globals().timer_factory = lua.execute('return function(addon, RXPFrame, BarContainer)\n' + sort_timers + '\nreturn addon.SortTimers end')
lua.execute(r'''
local frame=addon.RXPFrame
local container=NewFrame(); container.height=16; container.bars={}
function container:SetHeight(h) self.actualHeight=h end
frame.BarContainer=container
local first,second=NewFrame(),NewFrame()
first.exp=200; second.exp=100; first.running=true; second.running=true
container.bars.flight=first
local sort=timer_factory(addon,frame,container)
sort(addon)
assert(frame.phyzTimerHeight==24)
assert(container.points[1][1]=='BOTTOMLEFT' and container.points[1][2]==frame.Footer and container.points[1][3]=='TOPLEFT')
assert(first.parent==container and first.points[1][2]==container)
local point=frame.BottomFrame.points[#frame.BottomFrame.points]
assert(point[5]==66, 'Content must reserve a timer strip above footer when targets are empty')
container.bars.boat=second
sort(addon)
assert(frame.phyzTimerHeight==43 and container.actualHeight==35)
assert(second.points[1][2]==container and second.points[1][5]==-19, 'Timers must use flat, separated anchors')
local target=NewFrame(); target.title=NewFrame(); target.title.text=NewFrame()
local button=NewFrame(); button.targetData={name='Flight Master'}
target.friendlyTargetButtons={button}; target.enemyTargetButtons={}
addon.targeting.activeTargetFrame=target
addon.settings.profile.enableTargetFrame=true
sort(addon)
local anchor=frame.phyzTargetPanel.points[#frame.phyzTargetPanel.points]
assert(anchor[5]==50, 'Targets must move above the reserved timer strip')
point=frame.BottomFrame.points[#frame.BottomFrame.points]
assert(point[5]==156, 'Step content must clear both targets and timers')
addon.targeting.activeTargetFrame=nil
first.running=nil; second.running=nil
sort(addon)
assert(not next(container.bars), 'Stopped timers must be purged even after inherited hiding')
assert(frame.phyzTimerHeight==0)
point=frame.BottomFrame.points[#frame.BottomFrame.points]
assert(point[5]==42, 'Stopping all timers must reclaim reserved space')
''')
print('Footer/timers: matching icon geometry, one/two timer strips, flat stacking and released space passed.')

on_hide = re.search(r'local function OnHide\(self\).*?^end', timer_source, re.M | re.S)[0]
lua.globals().timer_hide_factory = lua.execute('return function(RXPFrame, BarContainer, addon)\n' + on_hide + '\nreturn OnHide end')
lua.execute(r'''
local root,container,bar=NewFrame(),{bars={}},NewFrame()
root:Hide(); bar.phyzDocked=true; bar.running=true
function bar:GetLabel() return 'Flight' end
container.bars.Flight=bar
local engine={SortTimers=function() error('Inherited hide must not discard a running timer') end}
local hide=timer_hide_factory(root,container,engine)
hide(bar)
assert(container.bars.Flight==bar)
''')
print('Timer minimization: running countdown survives inherited parent hiding.')

# Exercise the real active-action list and secure-button update function, not a
# copied algorithm: disabled/orphaned actions and 100 identical updates.
action_source = (ROOT / 'PhyzLeveling' / 'ActiveItemFrame.lua').read_text(encoding='utf-8')
owner = re.search(r'local function HasActiveOwner\(kind, id\).*?^end', action_source, re.M | re.S)[0]
actions = re.search(r'local function GetActiveItemList\(ref\).*?^end', action_source, re.M | re.S)[0]
update_items = re.search(r'function addon.UpdateItemFrame\(itemFrame\).*?^end', action_source, re.M | re.S)[0]
lua.globals().actions_factory = lua.execute("return function(addon) local format=string.format; local GetSpellInfo=function(id) return 'Spell '..id,'',123 end; local GetItemInfo=function(id) return 'Item '..id,nil,nil,nil,nil,nil,nil,nil,nil,123 end; local GetInventoryItemID=function() end; local GetContainerNumSlots=function() addon.bagScans=(addon.bagScans or 0)+1; return 1 end; local GetContainerItemID=function() return 123 end; local UpdateCooldowns=function() end;\n" + owner + '\n' + actions + '\n' + update_items + '\nreturn GetActiveItemList,addon.UpdateItemFrame end')
lua.execute(r'''
INVSLOT_LAST_EQUIPPED=0; BACKPACK_CONTAINER=0; KEYRING_CONTAINER=nil; NUM_BAG_FRAMES=0
local methods=getmetatable(NewFrame()).__index
function methods:GetStringWidth() return 40 end
function methods:SetAttribute(k,v) self.attributes=self.attributes or {}; self.attributes[k]=v; self.attributeWrites=(self.attributeWrites or 0)+1 end
function methods:Clear() self.clearCalls=(self.clearCalls or 0)+1 end
local engine={activeTheme={name='WoW Classic'},v2={},player={},
 settings={profile={showEnabled=true}},activeSpells={[100]=true,[150]=true,[200]=false},
 activeItems={[123]=true},activeMacros={['123:Test']='/cast Test'}}
function engine.v2:IsGuideWindowEnabled() return false end
function engine.IsPlayerSpell() return true end
local step={index=42,active=true,activeSpells={[100]=true,[200]=true},activeItems={[123]=true},activeMacros={['123:Test']=true}}
engine.RXPFrame={activeSteps={step}}
local list,update=actions_factory(engine)
local found=list()
assert(#found==3 and found[1].id==123 and found[2].macroKey=='123:Test' and found[3].id==100)
local frame=NewFrame(); frame.title=NewFrame(); frame.title.text=NewFrame(); frame.buttonList={}; frame.phyzInlineManaged=true; frame.alpha=0
for i=1,3 do
 local b=NewFrame(); b.icon=NewFrame(); b.cooldown=NewFrame(); frame.buttonList[i]=b
end
engine.activeItemFrame=frame
update(frame)
local writes=0
for _,b in ipairs(frame.buttonList) do writes=writes+(b.attributeWrites or 0) end
for i=1,100 do update(frame) end
local after=0
for _,b in ipairs(frame.buttonList) do after=after+(b.attributeWrites or 0) end
assert(after==writes and frame.alpha==0, 'Identical refreshes must not rewrite secure actions or restore the floating frame')
engine.activeSpells[100]=false
update(frame)
assert(not frame.buttonList[3].shown, 'Removed spells must disappear from the reused pool')
engine.activeItems={}
local scans=engine.bagScans
list()
assert(engine.bagScans==scans, 'Spell/macro-only lists must not scan bags')
engine.activeItems={[123]=false}
list()
assert(engine.bagScans==scans, 'Disabled item entries must not trigger bag scans')
engine.currentGuide={steps={[42]={index=42}}}
assert(#list()==0, 'Previous-guide action ownership must not survive a guide switch')
engine.currentGuide=nil
step.active=false
assert(#list()==0, 'Actions from inactive steps must not appear')
InCombatLockdown=function() return true end
local cached=frame.phyzActionSignature
update(frame)
assert(frame.phyzActionSignature==cached, 'Secure action changes must defer in combat')
InCombatLockdown=function() return false end
''')
# Orphaned and disabled inline actions must not fall back to the floating box.
lua.execute(r'''
local frame=addon.RXPFrame
frame.ScrollChild={framePool={}}
frame.activeSteps={}
local orphan=NewFrame(); orphan.spell=true; orphan.itemId=999
addon.activeItemFrame=NewFrame(); addon.activeItemFrame.buttonList={orphan}
addon.DockActiveItems()
assert(not orphan.shown and addon.activeItemFrame.alpha==0)
local row=NewFrame(); row.step={index=46,active=true,activeMacros={['123:Test']=true}}
frame.ScrollChild.framePool[46]=row; frame.activeSteps={row.step}
local macro=NewFrame(); macro.macro=true; macro.macroKey='123:Test'
macro.attributes={type1='macro',macrotext='/cast Test'}
addon.activeItemFrame.buttonList={macro}
addon.DockActiveItems()
assert(macro.parent==frame.phyzItemClip and row.phyzInlineItems==1)
assert(macro.attributes.macrotext=='/cast Test')
addon.settings.profile.disableItemWindow=true
addon.DockActiveItems()
assert(not macro.shown and row.phyzInlineItems==nil)
addon.settings.profile.disableItemWindow=false
macro:Show()
row.step={index=46,active=true}
addon.DockActiveItems()
assert(not macro.shown, 'Stale guide rows must not receive old spell/macro buttons')
''')
cooldowns = re.search(r'local function UpdateCooldowns\(\).*?^end', action_source, re.M | re.S)[0]
lua.globals().cooldown_factory = lua.execute("return function(addon) local GetContainerItemID=function() return 123 end; local GetContainerItemCooldown=function() return 10,30,1 end; local GetItemCooldown=function() error('Known bag slots must not trigger full bag searches') end; local GetSpellCooldown=function() return 10,30 end;\n" + cooldowns + '\nreturn UpdateCooldowns end')
lua.execute(r'''
local b=NewFrame(); b.itemId=123; b.bag=0; b.slot=1; b.cooldown=NewFrame()
function b.cooldown:SetCooldown() self.setCalls=(self.setCalls or 0)+1 end
local engine={activeItemFrame=NewFrame(),IsSecretValue=function() return false end}
engine.activeItemFrame.buttonList={b}
local update=cooldown_factory(engine)
update(); update()
assert(b.cooldown.setCalls==1, 'Unchanged cooldowns must not restart their animation')
''')
print('Action flicker/performance: active ownership, false entries, 100 unchanged updates, orphan suppression, macro actions, combat and cooldown caching passed.')
