local _, addon = ...
local bags = C_Container or _G
local itemAPI = C_Item or _G
local GetItemInfo = C_Item and C_Item.GetItemInfo or _G.GetItemInfo
local itemTags = {collect=true, use=true, equip=true, buy=true, buyAll=true, buyUntilBroke=true}
local scanTooltip

local function TooltipQuestInLog(bag, slot)
    local lines = {}
    if C_TooltipInfo and C_TooltipInfo.GetBagItem then
        local data = C_TooltipInfo.GetBagItem(bag, slot)
        for _, line in ipairs(data and data.lines or {}) do
            if line.leftText then lines[#lines+1] = line.leftText end
            if line.rightText then lines[#lines+1] = line.rightText end
        end
    else
        scanTooltip = scanTooltip or CreateFrame('GameTooltip', 'PhyzCleanupScanTooltip', UIParent, 'GameTooltipTemplate')
        scanTooltip:SetOwner(UIParent, 'ANCHOR_NONE')
        scanTooltip:ClearLines()
        scanTooltip:SetBagItem(bag, slot)
        for i=1,scanTooltip:NumLines() do
            for _, side in ipairs({'Left','Right'}) do
                local text = _G['PhyzCleanupScanTooltipText'..side..i]
                if text and text:GetText() then lines[#lines+1] = text:GetText() end
            end
        end
        scanTooltip:Hide()
    end
    local text = table.concat(lines, '\n'):gsub('|c%x%x%x%x%x%x%x%x',''):gsub('|r','')
    local count = C_QuestLog and C_QuestLog.GetNumQuestLogEntries or _G.GetNumQuestLogEntries
    if not count then return false end
    for i=1,count() do
        local title, header
        if C_QuestLog and C_QuestLog.GetInfo then
            local info = C_QuestLog.GetInfo(i)
            title, header = info and info.title, info and info.isHeader
        elseif _G.GetQuestLogTitle then
            local legacyTitle, level, group, isHeader = _G.GetQuestLogTitle(i)
            title, header = legacyTitle, isHeader
        end
        -- Completed objectives remain in the quest log until handed in. Never
        -- treat the Complete flag as evidence that their items are disposable.
        if title and not header and text:find(title, 1, true) then return true end
    end
    return false
end

local function Snapshot(bag, slot)
    local id = bags.GetContainerItemID(bag, slot)
    if not id then return end
    local info = bags.GetContainerItemInfo(bag, slot)
    if type(info) == 'table' then
        return {id=id, count=info.stackCount or 1, locked=info.isLocked,
            link=info.hyperlink, icon=info.iconFileID}
    end
    local icon, count, locked, _, _, _, link = bags.GetContainerItemInfo(bag, slot)
    return {id=id, count=count or 1, locked=locked, link=link, icon=icon}
end

local function GuideNeedsItem(id)
    local guide = addon.currentGuide
    local current = addon.GetGuideProgress() or 1
    for i, step in ipairs(guide and guide.steps or {}) do
        if (i >= current or step.active) and not step.completed
            and not (addon.IsQuestCheckedStep and addon.IsQuestCheckedStep(step, guide)) then
            for _, e in ipairs(step.elements or {}) do
                if itemTags[e.tag] and (tonumber(e.id) == id or tonumber(e.itemId) == id) then
                    return true
                end
            end
        end
    end
end

-- Reasons are evidence for review, never a claim that an item has no other use.
function addon.ClassifyBagQuestItem(bag, slot)
    local item = Snapshot(bag, slot)
    if not item then return end
    local name, link, _, _, _, _, _, _, _, icon, _, class = GetItemInfo(item.id)
    local quest = bags.GetContainerItemQuestInfo and bags.GetContainerItemQuestInfo(bag, slot)
    local isQuest, questID, active
    if type(quest) == 'table' then
        isQuest, questID, active = quest.isQuestItem, quest.questID, quest.isActive
    elseif bags.GetContainerItemQuestInfo then
        isQuest, questID, active = bags.GetContainerItemQuestInfo(bag, slot)
    end
    if class ~= 12 and not isQuest and not questID then return end
    item.bag, item.slot, item.questID = bag, slot, questID
    item.name, item.link, item.icon = name or ('Item '..item.id), link or item.link, icon or item.icon
    local onQuest = questID and addon.IsOnQuest and addon.IsOnQuest(questID)
    if not name then
        item.blocked, item.reason = true, 'Item data not loaded; scan again.'
        if itemAPI.RequestLoadItemDataByID then itemAPI.RequestLoadItemDataByID(item.id) end
    elseif active or onQuest or TooltipQuestInLog(bag, slot) then
        item.blocked, item.reason = true, 'Keep: quest is still in your log, including quests ready to hand in.'
    elseif GuideNeedsItem(item.id) then
        item.blocked, item.reason = true, 'Keep: referenced by an unfinished step in this guide.'
    elseif questID and addon.IsQuestTurnedIn and addon.IsQuestTurnedIn(questID) then
        item.reason = 'Review: associated quest turned in; other uses are not ruled out.'
        item.priority, item.turnedIn = 1, true
    elseif PHYZ2CData and PHYZ2CData.discardPile and PHYZ2CData.discardPile[item.id] then
        item.reason = 'Review: marked for disposal by you or the guide.'
        item.priority = 2
    elseif questID then
        item.blocked, item.reason = true, 'Unverified: quest not turned in. Keep until its use is confirmed.'
    else
        item.blocked, item.reason = true, 'Unverified: no reliable quest link. Deletion is disabled.'
    end
    if item.locked then item.blocked, item.reason = true, 'Keep: item is locked or in use.' end
    return item
end

function addon.ScanBagQuestItems()
    local found = {}
    for bag=0, NUM_BAG_SLOTS or 4 do
        for slot=1, bags.GetContainerNumSlots(bag) do
            local item = addon.ClassifyBagQuestItem(bag, slot)
            if item and item.turnedIn and not item.blocked then found[#found+1] = item end
        end
    end
    table.sort(found, function(a,b)
        local pa, pb = a.blocked and 4 or a.priority or 3, b.blocked and 4 or b.priority or 3
        if pa ~= pb then return pa < pb end
        if a.bag ~= b.bag then return a.bag < b.bag end
        return a.slot < b.slot
    end)
    return found
end

function addon.DeleteReviewedQuestItem(item)
    if InCombatLockdown() or GetCursorInfo() then return false end
    -- Bag sorting, stack changes, new quests and guide progress may have changed
    -- since the review. Never pick up a different item or stack by stale slot.
    local now = addon.ClassifyBagQuestItem(item.bag, item.slot)
    if not now or not now.turnedIn or now.blocked or now.id ~= item.id or now.count ~= item.count then
        print('Phyz: item changed or is now protected. Scan and review it again.')
        return false
    end
    bags.PickupContainerItem(item.bag, item.slot)
    local kind, id = GetCursorInfo()
    if kind ~= 'item' or id ~= item.id then
        ClearCursor()
        return false
    end
    DeleteCursorItem()
    return true
end

StaticPopupDialogs.PHYZ_DELETE_QUEST_ITEM = {
    text='Delete this entire stack?\n%s\n\nThis scan cannot rule out every future use. Deletion cannot be undone.',
    button1=DELETE, button2=CANCEL, timeout=0, whileDead=true, hideOnEscape=true,
    preferredIndex=3,
    OnAccept=function(_, data)
        addon.DeleteReviewedQuestItem(data)
        if addon.bagCleanupFrame then addon.bagCleanupFrame:Refresh() end
    end,
}

function addon.OpenBagQuestCleanup()
    if InCombatLockdown() then print('Phyz: review bag items after combat.'); return end
    local f = addon.bagCleanupFrame
    if not f then
        f = CreateFrame('Frame', 'PhyzBagQuestCleanup', UIParent, 'BasicFrameTemplateWithInset')
        f:SetSize(600, 520)
        f:SetPoint('CENTER')
        f:SetFrameStrata('DIALOG')
        f:SetClampedToScreen(true)
        f:SetMovable(true)
        f:EnableMouse(true)
        f:RegisterForDrag('LeftButton')
        f:SetScript('OnDragStart', f.StartMoving)
        f:SetScript('OnDragStop', f.StopMovingOrSizing)
        f.TitleText:SetText('Phyz - Turned-in quest items')
        f.note=f:CreateFontString(nil,'OVERLAY','GameFontHighlightSmall')
        f.note:SetPoint('TOPLEFT',18,-34); f.note:SetWidth(560)
        f.note:SetJustifyH('LEFT')
        f.note:SetText('Only items linked to quests confirmed handed in are shown. Unverified and known-needed items are excluded. Other uses cannot be ruled out; review each stack before deleting.')
        f.rows={}
        for i=1,6 do
            local row=CreateFrame('Frame',nil,f)
            row:SetSize(560,59); row:SetPoint('TOPLEFT',18,-86-(i-1)*60)
            row.icon=row:CreateTexture(nil,'ARTWORK'); row.icon:SetSize(28,28)
            row.icon:SetPoint('TOPLEFT',0,-3)
            row.name=row:CreateFontString(nil,'OVERLAY','GameFontNormal')
            row.name:SetPoint('TOPLEFT',36,-3); row.name:SetWidth(425); row.name:SetJustifyH('LEFT')
            row.reason=row:CreateFontString(nil,'OVERLAY','GameFontHighlightSmall')
            row.reason:SetPoint('TOPLEFT',36,-23); row.reason:SetWidth(425); row.reason:SetJustifyH('LEFT')
            row.delete=CreateFrame('Button',nil,row,'UIPanelButtonTemplate')
            row.delete:SetSize(76,23); row.delete:SetPoint('TOPRIGHT',0,-4); row.delete:SetText('Delete...')
            row.delete:SetScript('OnClick',function()
                if row.item and not row.item.blocked then
                    StaticPopup_Show('PHYZ_DELETE_QUEST_ITEM', (row.item.link or row.item.name)..' x'..row.item.count..'\n'..row.item.reason,nil,row.item)
                end
            end)
            row:EnableMouse(true)
            row:SetScript('OnEnter',function(self)
                if self.item then GameTooltip:SetOwner(self,'ANCHOR_RIGHT'); GameTooltip:SetBagItem(self.item.bag,self.item.slot); GameTooltip:Show() end
            end)
            row:SetScript('OnLeave',function() GameTooltip:Hide() end)
            f.rows[i]=row
        end
        f.status=f:CreateFontString(nil,'OVERLAY','GameFontHighlightSmall')
        f.status:SetPoint('BOTTOM',0,55)
        local function Button(label,x,callback)
            local b=CreateFrame('Button',nil,f,'UIPanelButtonTemplate')
            b:SetSize(150,25); b:SetPoint('BOTTOMLEFT',x,18); b:SetText(label); b:SetScript('OnClick',callback)
            return b
        end
        f.prev=Button('< Previous',18,function() f.page=math.max(1,f.page-1); f:Refresh() end)
        Button('Scan bags',224,function() f:Refresh(true) end)
        f.next=Button('Next >',430,function() f.page=f.page+1; f:Refresh() end)
        function f:Refresh(reset)
            if reset then self.page=1 end
            self.items=addon.ScanBagQuestItems()
            local pages=math.max(1,math.ceil(#self.items/6))
            self.page=math.min(self.page or 1,pages)
            for i,row in ipairs(self.rows) do
                local item=self.items[(self.page-1)*6+i]
                row.item=item; row:SetShown(item~=nil)
                if item then
                    row.icon:SetTexture(item.icon)
                    row.name:SetText(item.name..' x'..item.count..'  (bag '..item.bag..', slot '..item.slot..')')
                    row.reason:SetText(item.reason)
                    row.delete:SetText(item.blocked and 'Keep' or 'Delete...')
                    row.delete:SetEnabled(not item.blocked)
                end
            end
            self.status:SetText(#self.items==0 and 'No eligible items linked to handed-in quests found. Unknown quest links are excluded.' or (#self.items..' stacks - Page '..self.page..' / '..pages))
            self.prev:SetEnabled(self.page>1); self.next:SetEnabled(self.page<pages)
        end
        addon.bagCleanupFrame=f
    end
    f:Refresh(true); f:Show()
end
