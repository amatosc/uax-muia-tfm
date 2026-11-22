-- Solo para la salida pptx (se aplica antes de los filtros de Quarto). Cada {{< embed >}} llega envuelto en las celdas
-- del notebook (quarto-embed-nb-cell > cell > cell-output-display), y con ese envoltorio Quarto no pasa la figura a
-- PowerPoint: la diapositiva se queda solo con el pie. Se sustituye cada celda incrustada por su contenido:
-- - una figura, por su primera imagen, sin pie (el titular de la diapositiva ya da el mensaje);
-- - una tabla, por la tabla, también sin pie.
local function unwrap(cell)
  local img, tbl
  cell:walk({
    Image = function(i) img = img or i end,
    Table = function(t) tbl = tbl or t end,
  })
  if tbl then
    tbl.caption = pandoc.Caption()
    tbl.identifier = ""
    return tbl
  end
  if img then
    img.caption = {}
    img.identifier = ""
    return pandoc.Para({ img })
  end
end

function Div(div)
  if div.classes:includes("quarto-embed-nb-cell") then
    return unwrap(div)
  end
end
