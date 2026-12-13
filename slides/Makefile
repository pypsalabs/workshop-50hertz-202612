# Builds every mini deck slides/<block>/slides.tex into public/workshop/<block>.pdf.
# Usage: make -C slides            (all decks)
#        make -C slides redispatch (one deck)
# Requires latexmk and lualatex with the Inter and fontawesome5 packages.
DECKS := $(patsubst %/slides.tex,%,$(wildcard */slides.tex))
OUT := ../public/workshop

all: $(DECKS)

$(DECKS): %: $(OUT)/%.pdf

.SECONDEXPANSION:
$(OUT)/%.pdf: %/slides.tex $$(wildcard %/figures/*) deckstyle.sty beamerthemePyPSALabs.sty beamercolorthemePyPSALabs.sty
	cd $* && TEXINPUTS=..: latexmk -lualatex -interaction=nonstopmode -halt-on-error -quiet slides.tex
	cp $*/slides.pdf $@

clean:
	for d in $(DECKS); do (cd $$d && latexmk -C -quiet slides.tex); done

.PHONY: all clean $(DECKS)
