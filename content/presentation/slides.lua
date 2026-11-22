-- Elementos visuales de las diapositivas. En revealjs se dibujan; en pptx se descartan hasta tener la plantilla de la UAX.
--
-- Antetítulo: `## Título {kicker="Resultados"}` escribe «Resultados» en pequeño encima del título.
-- Icono: `::: {.card icon="tag"}` pone el icono al principio de la tarjeta (nombres en ICONS).

local is_reveal = quarto.doc.is_format("revealjs")

-- Iconos de trazo, 24 × 24, en el color del texto (currentColor).
local ICONS = {
  tag = '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
  scale = '<path d="M12 4v16M7 20h10M4 7h16"/><path d="M4 7l-3 7a3.2 3.2 0 0 0 6 0zM20 7l-3 7a3.2 3.2 0 0 0 6 0z"/>',
  pause = '<circle cx="12" cy="12" r="9"/><path d="M10 9v6M14 9v6"/>',
  wave = '<path d="M2 15c2.5 0 3-8 6-8s3.5 10 7 10 4-6 7-6"/>',
  layers = '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
  grid = '<rect x="4" y="4" width="7" height="7"/><rect x="13" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/>',
  tree = '<path d="M12 3v18M12 8l-6 5M12 8l6 5M6 13v4M18 13v4"/>',
  chart = '<path d="M4 4v16h16"/><path d="M8 15l4-5 3 3 5-7"/>',
  shield = '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
  coins = '<circle cx="9" cy="9" r="6"/><path d="M16.5 9.6a6 6 0 1 1-6.9 6.9"/>',
  search = '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
  arrows = '<path d="M4 8h14l-3-3M20 16H6l3 3"/>',
  ban = '<circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8"/>',
}

function Header(h)
  local kicker = h.attributes.kicker
  if not kicker then return end
  h.attributes.kicker = nil
  if is_reveal then
    h.content:insert(1, pandoc.Span(kicker, { class = "kicker" }))
  end
  return h
end

function Div(div)
  local name = div.attributes.icon
  if not name then return end
  div.attributes.icon = nil
  if is_reveal and ICONS[name] then
    local svg = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
      .. 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' .. ICONS[name] .. '</svg>'
    div.content:insert(1, pandoc.RawBlock("html", svg))
  end
  return div
end
