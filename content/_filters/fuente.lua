-- Fuente de tablas y figuras: la pone en una línea propia al final del pie, con «Fuente:» en cursiva.
-- Si el pie no la lleva, añade la de los notebooks, que salen de los datos del estudio. Si la lleva en el texto (un
-- tbl-cap o fig-cap que termina en «Fuente: …»), la pasa a su línea; si ya está en su línea, como en la prosa, la deja.

local FUENTE = "elaboración propia con datos de Yahoo Finance."

local function source_line(rest)
  local line = pandoc.Inlines({ pandoc.LineBreak(), pandoc.Emph("Fuente:"), pandoc.Space() })
  line:extend(rest)
  return line
end

-- Inlines del pie con la fuente en su línea.
local function with_source(content)
  if not pandoc.utils.stringify(content):find("Fuente:", 1, true) then
    local result = pandoc.Inlines(content)
    result:extend(source_line(pandoc.Inlines(FUENTE)))
    return result
  end
  for i, inline in ipairs(content) do
    if inline.t == "Str" and inline.text == "Fuente:" then
      local result = pandoc.Inlines({ table.unpack(content, 1, i - 1) })
      while #result > 0 and result[#result].t == "Space" do
        result:remove(#result)
      end
      result:extend(source_line(pandoc.Inlines({ table.unpack(content, i + 2) })))
      return result
    end
  end
  return nil -- ya en su línea (en cursiva)
end

function FloatRefTarget(float)
  local caption = float.caption_long
  if caption == nil then
    return nil
  end
  -- Quarto guarda el pie como un bloque; por si acaso, también como lista de bloques.
  local block = caption.t and caption or caption[#caption]
  if not (block and (block.t == "Plain" or block.t == "Para")) then
    return nil
  end
  local content = with_source(block.content)
  if content == nil then
    return nil
  end
  block.content = content
  float.caption_long = caption
  return float
end
