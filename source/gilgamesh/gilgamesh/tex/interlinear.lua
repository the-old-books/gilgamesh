-- TeX owns typography; Lua walks the actual passage / line / word / sign data.
local M = {count = 0}
local escapes = {['\\']='\\textbackslash{}', ['{']='\\{', ['}']='\\}',
    ['%']='\\%', ['&']='\\&', ['#']='\\#', ['$']='\\$', ['_']='\\_',
    ['^']='\\textasciicircum{}', ['~']='\\textasciitilde{}'}
local function escape(s)
    return (tostring(s or ''):gsub('[\\{}%%&#$_^~]', escapes))
end

local function gloss_color(signs)
    local counts = {Signo=0, Signd=0, Signb=0, LostInk=0}
    for _, s in ipairs(signs) do
        local color = (s.glyph == '' or s.state == 'x') and 'LostInk' or 'Sign' .. s.state
        counts[color] = counts[color] + 1
    end
    local color, most = 'LostInk', 0
    -- Count the shades actually printed, choosing the lighter shade on ties.
    for _, candidate in ipairs({'Signb', 'LostInk', 'Signd', 'Signo'}) do
        if counts[candidate] > most then color, most = candidate, counts[candidate] end
    end
    return color
end

local function word(w)
    local signs = {}
    for i, s in ipairs(w.signs) do
        if i > 1 and not s.det and not w.signs[i-1].det then
            signs[#signs+1] = '\\GilJoin'
        end
        if s.glyph == '' or s.state == 'x' then
            signs[#signs+1] = '\\GilLost{' .. (s.state == 'x' and 'x' or 'lost') .. '}'
        else
            signs[#signs+1] = '\\GilSign{' .. escape(s.glyph) .. '}{' .. escape(s.reading) ..
                '}{' .. s.state .. '}{' .. (s.det and '1' or '0') .. '}'
        end
    end
    if #signs == 0 then signs[1] = '\\GilLost{lost}' end
    return '\\GilWord{' .. table.concat(signs) .. '}{' .. escape(w.gloss) ..
        '}{' .. gloss_color(w.signs) .. '}'
end

function M.load(path)
    M.passages = dofile(path)
end

function M.heading(key)
    local p = assert(M.passages[key], 'Unknown verse: ' .. key)
    tex.sprint('\\def\\GilReference{' .. escape(p.reference) .. '}')
end

function M.render(key)
    local p = assert(M.passages[key], 'Unknown verse: ' .. key)
    M.count = M.count + 1
    texio.write_nl('log', 'GEORGE TRANSLATION ' .. M.count .. ' OF 566')
    local words = {}
    for _, line in ipairs(p.lines) do
        for i, w in ipairs(line.words) do
            local rendered = word(w)
            if i == 1 then
                rendered = '\\GilLineStart{' .. escape(line.label) .. '}{' .. rendered .. '}'
            end
            words[#words+1] = rendered
        end
    end
    -- Ancient line boundaries identify the evidence, not the typeset row breaks.
    tex.sprint('\\GilInterlinear{' .. table.concat(words, '\\GilWordSpace ') .. '}')
    if #p.missing > 0 then
        tex.sprint('\\GilSourceNote{No word-level reading is supplied for ' ..
            escape(table.concat(p.missing, ', '):gsub('|', ' ')) .. '.}')
    end
    if p.note ~= '' then tex.sprint('\\GilSourceNote{' .. escape(p.note) .. '}') end
end

return M
