local addonName, addon = ...
local WHITE = 'Interface/Buttons/WHITE8X8'
local BORDER = 'Interface/DialogFrame/UI-DialogBox-Border'

-- The engine's progress is the main quest sequence. Sticky tasks can remain
-- active before it, and should be the first unfinished step presented to users.
local function IsFinishedStep(step)
    return step and (step.completed
        or (PHYZ2CData and PHYZ2CData.stepSkip and PHYZ2CData.stepSkip[step.index])
        or (addon.IsQuestCheckedStep and addon.IsQuestCheckedStep(step)))
end

local function IsNavigableStep(step)
    if not step or step.tip or step.hidewindow or step.hidetip then return false end
    local child = addon.RXPFrame.ScrollChild
    local row = child and child.framePool and child.framePool[step.index]
    -- Use the same visibility result as the rendered list, including level gates.
    return not (row and row.step == step and row.phyzRowHidden)
end

function addon.GetCurrentGuideStep()
    local current = addon.GetGuideProgress() or 1
    local steps = addon.currentGuide and addon.currentGuide.steps
    -- The engine counter can still point at a manually completed instruction,
    -- especially between completion and the next engine update. Keep the main
    -- route primary; concurrent tasks are presented separately below it.
    while steps and current < #steps and
        (IsFinishedStep(steps[current]) or not IsNavigableStep(steps[current])) do
        current = current + 1
    end
    return current
end

function addon.IsGuideFocusMode()
    return addon.settings.profile.phyzFocusMode ~= false
end

function addon.GetGuideRowOrder(pool)
    local rows, main = {}, addon.GetCurrentGuideStep()
    local focus = addon.IsGuideFocusMode()
    for _, row in ipairs(pool) do
        if not row:IsShown() then break end
        local step = row.step
        row.phyzFocusExcluded = focus and step and
            (not IsNavigableStep(step) or IsFinishedStep(step) or
                (step.index ~= main and not step.active)) or false
        row.phyzOrderIndex = #rows+1
        rows[#rows+1] = row
    end
    if focus then
        table.sort(rows, function(a,b)
            if a.phyzFocusExcluded ~= b.phyzFocusExcluded then return not a.phyzFocusExcluded end
            local ai, bi = a.step and a.step.index or a.index or a.phyzOrderIndex, b.step and b.step.index or b.index or b.phyzOrderIndex
            if (ai == main) ~= (bi == main) then return ai == main end
            return ai < bi
        end)
    end
    return rows
end

local function RowState(step, current)
    current = current or addon.GetCurrentGuideStep()
    if step.completed or (addon.IsQuestCheckedStep and addon.IsQuestCheckedStep(step))
        or (PHYZ2CData and PHYZ2CData.stepSkip and PHYZ2CData.stepSkip[step.index])
        or (not step.active and not step.sticky and step.index < current) then return 'done' end
    return step.index == current and 'current' or 'future'
end

function addon.StyleGuideRow(frame, current)
    if not frame.step then return end
    local state = RowState(frame.step, current)
    if not frame.phyzPanelTexture then
        local texture = frame:CreateTexture(nil, 'BACKGROUND')
        texture:SetAllPoints(frame)
        texture:SetTexture('Interface/DialogFrame/UI-DialogBox-Background')
        frame.phyzPanelTexture = texture
    end
    -- Native backdrop colours multiply an already dark texture. Use brighter
    -- tints here so the marble/grunge remains visible rather than becoming flat.
    if frame.phyzStyleState == state then return end
    frame.phyzStyleState = state
    frame:ClearBackdrop()
    if state == 'done' then
        frame.phyzPanelTexture:SetVertexColor(0.32, 0.31, 0.28, 1)
    elseif state == 'current' then
        frame.phyzPanelTexture:SetVertexColor(0.58, 0.46, 0.22, 1)
    else
        frame.phyzPanelTexture:SetVertexColor(0.65, 0.63, 0.57, 1)
    end
end

local function StepLocation(step)
    for _, e in ipairs(step.elements or {}) do
        local map, x, y = tonumber(e.zone), tonumber(e.x), tonumber(e.y)
        if e.tag == 'goto' and map and x and y and x >= 0 and x <= 100 and y >= 0 and y <= 100 then
            local info = C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
            if info and info.name then
                return string.format('%s - %.1f, %.1f', info.name, x, y)
            end
        end
    end
end

function addon.FormatGuideRow(frame, text)
    local current = addon.GetCurrentGuideStep()
    addon.StyleGuideRow(frame, current)
    local inset = frame.phyzInlineItems and -52 or -12
    if frame.phyzTextInset ~= inset then
        frame.text:SetPoint('RIGHT', frame, 'RIGHT', inset, 0)
        frame.phyzTextInset = inset
    end
    if not frame.phyzLocation then
        frame.phyzLocation = frame:CreateFontString(nil, 'OVERLAY')
        frame.phyzLocation:SetPoint('BOTTOMLEFT', frame, 'BOTTOMLEFT', 10, 7)
        frame.phyzLocation:SetPoint('BOTTOMRIGHT', frame, 'BOTTOMRIGHT', -12, 7)
        frame.phyzLocation:SetFont(addon.font, 10, '')
        frame.phyzLocation:SetTextColor(0.62, 0.60, 0.52)
        frame.phyzLocation:SetJustifyH('LEFT')
        frame.phyzLocation:SetWordWrap(false)
    end
    local location = text and text ~= '' and StepLocation(frame.step)
    if frame.phyzLocationValue ~= (location or '') then
        frame.phyzLocationValue = location or ''
        frame.phyzLocation:SetText(location or '')
        frame.phyzLocation:SetShown(not not location)
    end
    if not text or text == '' then return '' end
    local title = string.format('Step %d', frame.step.index)
    local state = RowState(frame.step, current)
    if state ~= 'done' then
        if frame.step.index == current then
            title = 'Do now - ' .. title
        elseif frame.step.active then
            title = 'Along the way - ' .. title
        else
            title = 'Upcoming - ' .. title
        end
    end
    if state == 'done' then
        -- Embedded NPC/item colour codes otherwise override the grey font colour.
        text = text:gsub('|c%x%x%x%x%x%x%x%x', ''):gsub('|r', '')
        return '|cFF888888' .. title .. '\n' .. text .. '|r'
    end
    local colour = frame.step.index == current and '|cFFFFD100'
        or frame.step.active and '|cFF90C8E8' or '|cFFB0A090'
    return colour .. title .. '|r\n' .. text
end

function addon.SetGuideRowText(frame, text)
    local formatted = addon.FormatGuideRow(frame, text)
    if frame.text:GetText() ~= formatted then frame.text:SetText(formatted) end
end

local function NativeButton(button, label)
    if not button.phyzNative then
        local native = CreateFrame('Button', nil, addon.RXPFrame.Footer, 'UIPanelButtonTemplate')
        native:SetScript('OnClick', function(_, mouseButton)
            local action = button:GetScript('OnClick')
            if action then action(button, mouseButton) end
        end)
        for _, event in ipairs({'OnEnter', 'OnLeave'}) do
            local handler = button:GetScript(event)
            if handler then native:SetScript(event, handler) end
        end
        button.phyzNative = native
    end
    local native = button.phyzNative
    native:SetText(label)
    button.phyzLabel = native:GetFontString()
    button.phyzLabel:SetFont(addon.font, 10, '')
    button:Hide()
    native:Show()
    return native
end

local function SkinScrollBar()
    if not addon.activeTheme or addon.activeTheme.name ~= 'WoW Classic' then return end
    local scrollbar = addon.RXPFrame.ScrollFrame and addon.RXPFrame.ScrollFrame.ScrollBar
    if not scrollbar then return end
    for _, direction in ipairs({'Up', 'Down'}) do
        local button = scrollbar['Scroll' .. direction .. 'Button']
        local prefix = 'Interface/Buttons/UI-ScrollBar-Scroll' .. direction .. 'Button-'
        button.Normal:SetTexture(prefix .. 'Up')
        button.Pushed:SetTexture(prefix .. 'Down')
        button.Highlight:SetTexture(prefix .. 'Highlight')
        button.Disabled:SetTexture(prefix .. 'Disabled')
        button.Normal:SetVertexColor(1, 0.85, 0.55)
        button.Pushed:SetVertexColor(1, 0.85, 0.55)
    end
    scrollbar:SetThumbTexture('Interface/Buttons/UI-ScrollBar-Knob')
    local thumb = scrollbar:GetThumbTexture()
    if thumb then
        thumb:SetVertexColor(0.85, 0.68, 0.38)
        thumb:SetSize(16, 24)
    end
end

local function SkinArrow()
    if not addon.activeTheme or addon.activeTheme.name ~= 'WoW Classic' then return end
    local arrow = addon.arrowFrame
    if not arrow or not arrow.texture then return end
    -- Native upright minimap pointer; the original engine still rotates it.
    arrow.texture:SetTexture('Interface/Minimap/MinimapArrow')
    arrow.texture:SetVertexColor(1, 0.82, 0.28, 1)
    arrow.text:SetTextColor(1, 0.87, 0.55)
    local p = addon.settings and addon.settings.profile
    arrow.text:SetFont(addon.font, math.max(11, p and p.arrowText or 9), 'OUTLINE')
end

function addon.ToggleGuideMinimized()
    if InCombatLockdown() then
        print('Phyz: minimize or restore the guide after combat.')
        return
    end
    local frame = addon.RXPFrame
    if not frame.phyzMinimizedBar then
        local bar = CreateFrame('Button', nil, UIParent, 'UIPanelButtonTemplate')
        bar:SetSize(170, 26)
        bar:SetPoint('TOPLEFT', frame, 'TOPLEFT', 0, 0)
        bar:SetText('Phyz Leveling  +')
        bar:SetFrameLevel(frame:GetFrameLevel() + 5)
        bar:SetScript('OnClick', addon.ToggleGuideMinimized)
        frame.phyzMinimizedBar = bar
        frame:HookScript('OnShow', function(self)
            if self.phyzMinimized then self:Hide() end
        end)
    end
    frame.phyzMinimized = not frame.phyzMinimized
    if frame.phyzMinimized then
        frame:Hide()
        frame.phyzMinimizedBar:Show()
    else
        frame.phyzMinimizedBar:Hide()
        frame:Show()
        if addon.SortTimers and frame.BarContainer then addon:SortTimers() end
    end
end

local function ApplySkin()
    if InCombatLockdown() then return end
    if not addon.activeTheme or addon.activeTheme.name ~= 'WoW Classic' then return end
    if addon.v2 and addon.v2:IsGuideWindowEnabled() then return end
    local frame = addon.RXPFrame
    if not frame or not frame.BottomFrame then return end
    local header, footer, body = frame.GuideName, frame.Footer, frame.BottomFrame
    -- Use the actual Blizzard window template; it supplies the frame's
    -- portrait ring, title bar, corner art, inset and close button at native UVs.
    if not frame.phyzChrome then
        local ok, chrome = pcall(CreateFrame, 'Frame', nil, frame, 'ButtonFrameTemplate')
        if not ok then chrome = CreateFrame('Frame', nil, frame, 'BasicFrameTemplateWithInset') end
        chrome:SetAllPoints(frame)
        chrome:EnableMouse(false)
        chrome:SetFrameLevel(frame:GetFrameLevel())
        local title = chrome.TitleText or (chrome.TitleContainer and chrome.TitleContainer.TitleText)
        if title then title:SetText('Phyz Leveling') end
        local portrait = chrome.portrait or (chrome.PortraitContainer and chrome.PortraitContainer.portrait)
        if portrait then portrait:SetTexture('Interface/Icons/INV_Misc_ScrollUnrolled01') end
        local close = chrome.CloseButton or chrome.closeButton
            or (chrome.TitleContainer and chrome.TitleContainer.CloseButton)
        if close then
            close:Hide()
        end
        local minimize = CreateFrame('Button', nil, chrome, 'UIPanelButtonTemplate')
        minimize:SetSize(24, 22)
        minimize:SetPoint('TOPRIGHT', chrome, 'TOPRIGHT', -5, -5)
        minimize:SetText('-')
        minimize:SetScript('OnClick', addon.ToggleGuideMinimized)
        minimize:SetScript('OnEnter', function(self)
            GameTooltip:SetOwner(self, 'ANCHOR_TOP')
            GameTooltip:SetText('Minimize guide', 1, 0.82, 0)
            GameTooltip:Show()
        end)
        minimize:SetScript('OnLeave', function() GameTooltip:Hide() end)
        frame.phyzClose = minimize
        frame.phyzChrome = chrome
    end
    frame:ClearBackdrop()
    header:SetFrameLevel(frame:GetFrameLevel() + 4)
    body:SetFrameLevel(frame:GetFrameLevel() + 3)
    footer:SetFrameLevel(frame:GetFrameLevel() + 4)
    header:ClearAllPoints()
    header:SetPoint('TOPLEFT', frame, 'TOPLEFT', 66, -27)
    header:SetPoint('TOPRIGHT', frame, 'TOPRIGHT', -24, -27)
    header:SetHeight(36)
    header:ClearBackdrop()
    header.bg:Hide()
    header.text:ClearAllPoints()
    header.text:SetAllPoints(header)
    header.text:SetFont(addon.font, 11, '')
    header.text:SetSpacing(2)
    header.text:SetWordWrap(true)
    header.text:SetTextColor(1, 0.82, 0)
    header.icon:Hide()
    header.classIcon:Hide()
    if header.phyzPortraitRing then header.phyzPortraitRing:Hide() end
    if not frame.phyzProgress then
        local progress = CreateFrame('StatusBar', nil, frame, 'BackdropTemplate')
        progress:SetStatusBarTexture('Interface/TargetingFrame/UI-StatusBar')
        progress:SetStatusBarColor(0.12, 0.55, 0.18)
        progress:SetBackdrop({bgFile = WHITE, edgeFile = 'Interface/Tooltips/UI-Tooltip-Border', edgeSize = 8})
        progress:SetBackdropColor(0.025, 0.025, 0.02, 1)
        progress:SetBackdropBorderColor(0.6, 0.48, 0.24, 1)
        progress.label = progress:CreateFontString(nil, 'OVERLAY', 'GameFontHighlightSmall')
        progress.label:SetPoint('CENTER')
        frame.phyzProgress = progress
    end
    local progress = frame.phyzProgress
    progress:ClearAllPoints()
    progress:SetPoint('TOPLEFT', frame, 'TOPLEFT', 24, -69)
    progress:SetPoint('TOPRIGHT', frame, 'TOPRIGHT', -26, -69)
    progress:SetHeight(12)
    progress:SetFrameLevel(frame:GetFrameLevel() + 4)
    local total = addon.currentGuide and #addon.currentGuide.steps or 0
    local current = total > 0 and math.min(addon.GetCurrentGuideStep(), total) or 0
    progress:SetMinMaxValues(0, math.max(total, 1))
    progress:SetValue(math.max(0, current - 1))
    progress.label:SetText(total > 0 and string.format('ROUTE %d / %d', current, total) or 'Choose a guide')
    body:ClearAllPoints()
    body:SetPoint('TOPLEFT', frame, 'TOPLEFT', 16, -91)
    body:SetPoint('BOTTOMRIGHT', frame, 'BOTTOMRIGHT', -20, 42 + (frame.phyzTimerHeight or 0))
    body:ClearBackdrop()
    footer:ClearAllPoints()
    footer:SetPoint('BOTTOMLEFT', frame, 'BOTTOMLEFT', 16, 12)
    footer:SetPoint('BOTTOMRIGHT', frame, 'BOTTOMRIGHT', -20, 12)
    footer:SetHeight(25)
    footer:ClearBackdrop()
    footer.bg:Hide()
    footer.text:Hide()
    footer.cog:SetParent(footer)
    local labels = {'', addon.IsGuideFocusMode() and 'All steps' or 'Active tasks'}
    if not frame.phyzBagCleanupButton then
        local button = CreateFrame('Button', nil, footer, 'UIPanelButtonTemplate')
        button:SetSize(22, 23)
        local icon = button:CreateTexture(nil, 'ARTWORK')
        icon:SetSize(16, 16)
        icon:SetPoint('CENTER')
        icon:SetTexture('Interface/Buttons/Button-Backpack-Up')
        button:SetScript('OnClick', function() addon.OpenBagQuestCleanup() end)
        button:SetScript('OnEnter', function(self)
            GameTooltip:SetOwner(self, 'ANCHOR_TOP')
            GameTooltip:SetText('Review quest items in bags', 1, 0.82, 0)
            GameTooltip:Show()
        end)
        button:SetScript('OnLeave', function() GameTooltip:Hide() end)
        frame.phyzBagCleanupButton = button
    end
    local function IconButton(original, texture, tooltip, x)
        local native = NativeButton(original, '')
        if not native.phyzIcon then
            native.phyzIcon = native:CreateTexture(nil, 'ARTWORK')
            native.phyzIcon:SetSize(16, 16)
            native.phyzIcon:SetPoint('CENTER')
        end
        native.phyzIcon:SetTexture(texture)
        native:ClearAllPoints()
        native:SetPoint('LEFT', footer, 'LEFT', x, 0)
        native:SetSize(24, 23)
        native:SetFrameLevel(footer:GetFrameLevel() + 2)
        native:SetScript('OnEnter', function(self)
            GameTooltip:SetOwner(self, 'ANCHOR_TOP')
            GameTooltip:SetText(tooltip, 1, 0.82, 0)
            GameTooltip:Show()
        end)
        native:SetScript('OnLeave', function() GameTooltip:Hide() end)
    end
    IconButton(footer.cog, 'Interface/Icons/Trade_Engineering', 'Settings and guides', 0)
    IconButton(addon.questCheckButton, 'Interface/Buttons/UI-CheckBox-Check', 'Check completed guide quests', 60)
    frame.phyzBagCleanupButton:ClearAllPoints()
    frame.phyzBagCleanupButton:SetPoint('LEFT', footer, 'LEFT', 30, 0)
    frame.phyzBagCleanupButton:SetSize(24, 23)
    frame.phyzBagCleanupButton:SetFrameLevel(footer:GetFrameLevel() + 2)
    local view = NativeButton(addon.phyzCurrentButton, labels[2])
    view:ClearAllPoints()
    view:SetPoint('LEFT', footer, 'LEFT', 90, 0)
    view:SetSize(math.max(70, frame:GetWidth() - 126), 23)
    view:SetFrameLevel(footer:GetFrameLevel() + 2)
    footer.icon:ClearAllPoints()
    footer.icon:SetPoint('BOTTOMRIGHT', frame, 'BOTTOMRIGHT', -2, 2)
    SkinScrollBar()
    if addon.SortTimers and frame.BarContainer then addon:SortTimers()
    elseif addon.DockActiveTargets then addon.DockActiveTargets() end
end

local skinRunning, skinPending = false, false
local function Skin()
    if skinRunning then return end
    skinRunning = true
    local ok, message = pcall(ApplySkin)
    skinRunning = false
    if not ok then error(message) end
end

local function ScheduleSkin()
    if skinRunning or skinPending then return end
    skinPending = true
    C_Timer.After(0, function()
        skinPending = false
        Skin()
    end)
end

local function UpdateProgress()
    local bar = addon.RXPFrame.phyzProgress
    if not bar then return end
    local total = addon.currentGuide and #addon.currentGuide.steps or 0
    local current = total > 0 and math.min(addon.GetCurrentGuideStep(), total) or 0
    bar:SetMinMaxValues(0, math.max(total, 1))
    bar:SetValue(math.max(0, current - 1))
    bar.label:SetText(total > 0 and string.format('ROUTE %d / %d', current, total) or 'Choose a guide')
end

-- Run after upstream refreshes so its banner never covers the native colours.
hooksecurefunc(addon, 'SetupGuideWindow', Skin)
hooksecurefunc(addon.RXPFrame, 'UpdateVisuals', Skin)
hooksecurefunc(addon, 'RenderFrame', Skin)
hooksecurefunc(addon, 'UpdateGuideFontSize', Skin)
hooksecurefunc(addon.RXPFrame, 'UpdateScrollBar', SkinScrollBar)
hooksecurefunc(addon.arrowFrame, 'UpdateVisuals', SkinArrow)
hooksecurefunc(addon, 'SetupArrow', SkinArrow)
hooksecurefunc(addon, 'OnInitialize', SkinArrow)

function addon.DockActiveItems()
    if InCombatLockdown() or addon.v2:IsGuideWindowEnabled() then return end
    local root, items = addon.RXPFrame, addon.activeItemFrame
    if not items or not root.ScrollChild then return end
    if not root.phyzItemClip then
        local clip = CreateFrame('Frame', nil, root.BottomFrame)
        clip:SetAllPoints(root.ScrollFrame)
        clip:SetClipsChildren(true)
        clip:EnableMouse(false)
        root.phyzItemClip = clip
    end
    local clip = root.phyzItemClip
    local changed, external = false, false
    local counts = {}
    for index, button in ipairs(items.buttonList or {}) do
        if button:IsShown() then
            local owner
            for _, step in ipairs(root.activeSteps or {}) do
                local matches = button.spell and step.activeSpells and step.activeSpells[button.itemId]
                    or not button.spell and button.itemId and step.activeItems and step.activeItems[button.itemId]
                if matches and root.ScrollChild.framePool[step.index] then
                    owner = root.ScrollChild.framePool[step.index]
                    if step.index == addon.GetGuideProgress() then break end
                end
            end
            if owner then
                counts[owner] = (counts[owner] or 0) + 1
                if button.phyzOwner ~= owner or button.phyzSlot ~= counts[owner] then
                button:ClearAllPoints()
                button:SetParent(clip)
                button:SetPoint('TOPRIGHT', owner, 'TOPRIGHT', -10, -10 - (counts[owner] - 1) * 30)
                button:SetSize(28, 28)
                button:SetFrameLevel(clip:GetFrameLevel() + 2)
                button.phyzOwner, button.phyzSlot = owner, counts[owner]
                end
            else
                -- Unmatched spells/macros keep their original working container.
                if button.phyzOwner ~= items or button.phyzSlot ~= index then
                button:ClearAllPoints()
                button:SetParent(items)
                button:SetPoint('BOTTOMLEFT', items, 'BOTTOMLEFT', 4 + (index - 1) * 27, 2)
                button:SetSize(25, 25)
                button.phyzOwner, button.phyzSlot = items, index
                end
                external = true
            end
        end
    end
    for _, row in pairs(root.ScrollChild.framePool or {}) do
        if row.phyzInlineItems ~= counts[row] then
            row.phyzInlineItems = counts[row]
            changed = true
        end
    end
    -- A transparent legacy container must not intercept world clicks.
    items:EnableMouse(external)
    if items.title then items.title:EnableMouse(external) end
    items:SetAlpha(external and 1 or 0)
    if changed then addon.updateBottomFrame = true end
end
hooksecurefunc(addon, 'UpdateItemFrame', addon.DockActiveItems)

local function SkinTargets()
    if InCombatLockdown() then return end
    if addon.settings.profile.hideActiveTargetsBackground then return end
    local target = addon.targeting and addon.targeting.activeTargetFrame
    if not target or not addon.activeTheme or addon.activeTheme.name ~= 'WoW Classic' then return end
    target:SetBackdrop({
        bgFile = 'Interface/DialogFrame/UI-DialogBox-Background', edgeFile = BORDER,
        tile = true, tileSize = 32, edgeSize = 16,
        insets = {left = 4, right = 4, top = 4, bottom = 4},
    })
    target:SetBackdropColor(0.45, 0.45, 0.42, 1)
    target:SetBackdropBorderColor(0.82, 0.66, 0.36, 1)
    if target.title then
        target.title:SetBackdrop({bgFile = WHITE, edgeFile = 'Interface/Tooltips/UI-Tooltip-Border', edgeSize = 8})
        target.title:SetBackdropColor(0.12, 0.075, 0.025, 1)
        target.title:SetBackdropBorderColor(0.6, 0.48, 0.24, 1)
        if target.title.text then target.title.text:SetTextColor(1, 0.82, 0) end
    end
end
hooksecurefunc(addon.targeting, 'CreateTargetFrame', SkinTargets)
hooksecurefunc(addon.targeting, 'UpdateTargetFrame', SkinTargets)

function addon.DockActiveTargets()
    if InCombatLockdown() then return end
    if not addon.activeTheme or addon.activeTheme.name ~= 'WoW Classic' then return end
    if addon.v2:IsGuideWindowEnabled() then return end
    local frame = addon.RXPFrame
    local target = addon.targeting.activeTargetFrame
    if not frame.phyzTargetPanel then
        local panel = CreateFrame('Frame', nil, frame, 'BackdropTemplate')
        panel:SetBackdrop({bgFile = WHITE, edgeFile = 'Interface/Tooltips/UI-Tooltip-Border', edgeSize = 8})
        panel:SetBackdropColor(0.035, 0.032, 0.025, 1)
        panel:SetBackdropBorderColor(0.5, 0.4, 0.21, 1)
        panel.label = panel:CreateFontString(nil, 'OVERLAY', 'GameFontNormalSmall')
        panel.label:SetPoint('TOPLEFT', 10, -7)
        panel.label:SetText('Active targets - click to target')
        panel.caption = panel:CreateFontString(nil, 'OVERLAY', 'GameFontHighlightSmall')
        panel.caption:SetPoint('TOPLEFT', 44, -30)
        panel.caption:SetPoint('RIGHT', panel, 'RIGHT', -10, 0)
        panel.caption:SetJustifyH('LEFT')
        panel.caption:SetWordWrap(false)
        frame.phyzTargetPanel = panel
    end
    local panel = frame.phyzTargetPanel
    panel:ClearAllPoints()
    panel:SetPoint('BOTTOMLEFT', frame.Footer, 'TOPLEFT', 0, 7 + (frame.phyzTimerHeight or 0))
    panel:SetPoint('BOTTOMRIGHT', frame.Footer, 'TOPRIGHT', 0, 7 + (frame.phyzTimerHeight or 0))
    local count, first = 0, nil
    local columns = math.max(1, math.floor((frame:GetWidth() - 38) / 32))
    if target then
        target:SetParent(panel)
        target:ClearAllPoints()
        target:SetPoint('TOPLEFT', panel, 'TOPLEFT', 0, 0)
        target:SetMovable(false)
        target:SetClampedToScreen(false)
        target:SetScript('OnMouseDown', nil)
        target:SetScript('OnMouseUp', nil)
        target:ClearBackdrop()
        target.title:Hide()
        target.title:EnableMouse(false)
        target:SetFrameLevel(panel:GetFrameLevel() + 1)
        if addon.settings.profile.enableTargetFrame then
            for _, buttons in ipairs({target.friendlyTargetButtons, target.enemyTargetButtons}) do
                for _, button in ipairs(buttons or {}) do
                    if button:IsShown() and button.targetData then
                        local col, row = count % columns, math.floor(count / columns)
                        button:ClearAllPoints()
                        button:SetPoint('TOPLEFT', target, 'TOPLEFT', 10 + col * 32, -25 - row * 32)
                        button:SetSize(26, 26)
                        count = count + 1
                        first = first or button.targetData.name
                    end
                end
            end
        end
        target:SetSize(math.max(1, frame:GetWidth() - 18), 26 + math.max(1, math.ceil(count / columns)) * 32)
    end
    local height = count > 0 and (30 + math.ceil(count / columns) * 32) or 0
    panel:SetShown(count > 0)
    panel:SetHeight(math.max(1, height))
    panel.caption:SetText(count == 1 and first or count == 0 and 'No active targets for this step' or '')
    if count == 0 then
        panel.caption:ClearAllPoints()
        panel.caption:SetPoint('TOPLEFT', panel, 'TOPLEFT', 10, -30)
        panel.caption:SetPoint('RIGHT', panel, 'RIGHT', -10, 0)
    else
        panel.caption:ClearAllPoints()
        panel.caption:SetPoint('TOPLEFT', panel, 'TOPLEFT', 44, -30)
        panel.caption:SetPoint('RIGHT', panel, 'RIGHT', -10, 0)
    end
    frame.BottomFrame:SetPoint('BOTTOMRIGHT', frame, 'BOTTOMRIGHT', -20, (count > 0 and 51 + height or 42) + (frame.phyzTimerHeight or 0))
end
hooksecurefunc(addon.targeting, 'CreateTargetFrame', addon.DockActiveTargets)
hooksecurefunc(addon.targeting, 'UpdateTargetFrame', addon.DockActiveTargets)
local dockEvents = CreateFrame('Frame')
dockEvents:SetScript('OnEvent', function()
    if addon.targeting.activeTargetFrame then addon.targeting:UpdateTargetFrame() end
    addon.DockActiveTargets()
    addon.DockActiveItems()
end)
dockEvents:RegisterEvent('PLAYER_REGEN_ENABLED')
dockEvents:RegisterEvent('PLAYER_ENTERING_WORLD')

local footer = addon.RXPFrame.Footer
local currentButton = CreateFrame('Button', nil, footer)
currentButton:SetSize(20, 20)
currentButton:SetPoint('LEFT', footer.cog, 'RIGHT', 30, 0)
currentButton:SetNormalTexture('Interface/Buttons/UI-SpellbookIcon-NextPage-Up')
currentButton:SetHighlightTexture('Interface/Buttons/ButtonHilight-Square', 'ADD')
currentButton:SetScript('OnClick', function()
    if InCombatLockdown() then
        print('Phyz: switch guide views after combat.')
        return
    end
    local p, frame = addon.settings.profile, addon.RXPFrame
    local wasFocus = addon.IsGuideFocusMode()
    if wasFocus then p.phyzActiveHeight = frame:GetHeight()
    else p.phyzOverviewHeight = frame:GetHeight() end
    p.phyzFocusMode = not wasFocus
    local height = p.phyzFocusMode and (p.phyzActiveHeight or 400) or (p.phyzOverviewHeight or 560)
    frame:SetHeight(height)
    p.frameHeight = height
    Skin()
    if addon.currentGuide then
        frame.BottomFrame.UpdateFrame()
        frame.BottomFrame:StepScroll(addon.GetCurrentGuideStep())
    end
end)
currentButton:SetScript('OnEnter', function(self)
    GameTooltip:SetOwner(self, 'ANCHOR_TOP')
    GameTooltip:SetText(addon.IsGuideFocusMode() and 'Show all guide steps' or 'Show active tasks', 1, 0.82, 0)
    GameTooltip:AddLine('Active tasks shows Do now first, followed by Along the way tasks. All steps opens the full guide overview.', 1, 1, 1, true)
    GameTooltip:Show()
end)
currentButton:SetScript('OnLeave', function() GameTooltip:Hide() end)
addon.phyzCurrentButton = currentButton

-- Step advancement must not rebuild/reparent the entire UI synchronously.
-- Item and target updates already have their own completion hooks.
hooksecurefunc(addon, 'SetStep', UpdateProgress)
hooksecurefunc(addon.RXPFrame.BottomFrame, 'UpdateFrame', function(self, stepn)
    UpdateProgress()
    -- Pin a newly advanced route only after the full row reflow has finished.
    -- Routine objective updates must not snap away from along-the-way tasks.
    if addon.IsGuideFocusMode() and not stepn and not (self and self.step) then
        local frame = addon.RXPFrame
        local current = addon.GetCurrentGuideStep()
        if frame.phyzFocusRoute ~= current then
            frame.phyzFocusRoute = current
            frame.BottomFrame:StepScroll(current)
        end
    end
end)
addon.RXPFrame:HookScript('OnSizeChanged', ScheduleSkin)

function addon.UpdateActiveStepVisibility()
    local p = addon.settings and addon.settings.profile
    local current = addon.RXPFrame.CurrentStepFrame
    if not p or not p.showActiveStepBoxes then
        current:Hide()
    elseif addon.currentGuide and not addon.v2:IsGuideWindowEnabled() then
        -- Also undo the temporary alpha command offered before this setting.
        current:SetAlpha(1)
        current.UpdateText()
    end
end

-- The engine refreshes these frames as quests change. Hide the presentation
-- while allowing its step processing, quest detection and navigation to run.
addon.RXPFrame.CurrentStepFrame:HookScript('OnShow', function(self)
    local p = addon.settings and addon.settings.profile
    if p and not p.showActiveStepBoxes then self:Hide() end
end)

-- Apply the readability defaults once to existing profiles as well as new ones.
-- Later font choices remain under the player's control.
hooksecurefunc(addon.settings, 'InitializeDatabase', function()
    local p = addon.settings.profile
    if p and not p.phyzReadableLayout then
        p.guideFontSize = math.max(p.guideFontSize or 9, 12)
        p.phyzReadableLayout = true
    end
    if p and not p.phyzProfessionChrome then
        p.frameHeight = math.max(p.frameHeight or 0, 360)
        addon.RXPFrame:SetHeight(p.frameHeight)
        p.phyzProfessionChrome = true
    end
    if p and not p.phyzTaskLayout then
        p.phyzFocusMode = true
        p.phyzOverviewHeight = p.frameHeight or addon.RXPFrame:GetHeight()
        p.phyzActiveHeight = math.min(420, math.max(360, p.phyzOverviewHeight))
        p.frameHeight = p.phyzActiveHeight
        p.showActiveStepBoxes = false
        p.phyzTaskLayout = true
        addon.RXPFrame:SetHeight(p.frameHeight)
    end
    addon.UpdateActiveStepVisibility()
end)
