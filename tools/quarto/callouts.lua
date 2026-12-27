-- Writes callouts as plain HTML. Without a theme, Quarto turns them into block quotes that cannot be
-- collapsed. Callouts with a collapse option become <details> elements.

local function html(text)
  return pandoc.RawBlock("html", text)
end

function Callout(callout)
  local kind = callout.type
  local title = callout.title and pandoc.utils.stringify(callout.title) or ""
  if title == "" then
    title = kind:sub(1, 1):upper() .. kind:sub(2)
  end
  title = title:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;")

  local open, close
  if callout.collapse == nil then
    open = '<div class="callout callout-' .. kind .. '"><p class="callout-title">' .. title .. "</p>"
    close = "</div>"
  else
    local state = tostring(callout.collapse) == "false" and " open" or ""
    open = '<details class="callout callout-' .. kind .. '"' .. state .. "><summary>" .. title .. "</summary>"
    close = "</details>"
  end

  local blocks = pandoc.Blocks({ html(open) })
  blocks:extend(quarto.utils.as_blocks(callout.content))
  blocks:insert(html(close))
  return blocks
end
