-- Quita de la salida los comentarios <!-- EN: … --> de los .qmd, que preparan la edición inglesa (R4): sirven a
-- quien traduce, no a quien lee. Los comentarios van como HTML en bruto, dentro de un párrafo o solos entre bloques.
local function es_en(el)
  return el.format:match('html') and el.text:match('^%s*<!%-%-%s*EN:') ~= nil
end

function RawInline(el)
  if es_en(el) then return {} end
end

function RawBlock(el)
  if es_en(el) then return {} end
end
