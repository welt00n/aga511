-- The list of figures shows each caption's first sentence: a figure's short caption is set to its caption up to the
-- first word that ends in a period. Used by build_tcd.py for the PDF.
function Figure(figure)
  local first = figure.caption.long[1]
  if not first or (first.t ~= "Plain" and first.t ~= "Para") then
    return nil
  end
  local short = pandoc.Inlines({})
  for _, inline in ipairs(first.content) do
    short:insert(inline)
    if inline.t == "Str" and inline.text:match("%.$") then
      -- LaTeX's \caption[short] ends at the first ], so a bracket would cut it: keep the full caption then
      if pandoc.utils.stringify(short):find("[%[%]]") then
        return nil
      end
      figure.caption.short = short
      return figure
    end
  end
  return nil
end
