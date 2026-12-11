# Recipes are indented with TABs.
PY      ?= python
LECTURE ?= lectures/mefamm_aula_fem
NB      ?= $(LECTURE)/$(notdir $(LECTURE)).py

# Edit the notebook (live reload).
edit:
	cd $(dir $(NB)) && $(PY) -m marimo edit --watch $(notdir $(NB))

# Export: slides layout, handout (lecture material), or both -> docs/<lecture>/{slides,handout}/
slides:
	$(PY) tools/build.py slides --nb $(NB)

handout:
	$(PY) tools/build.py handout --nb $(NB)

all:
	$(PY) tools/build.py all --nb $(NB)

# Serve the exports locally: http://localhost:8000/<lecture>/slides/
serve:
	$(PY) -m http.server --directory docs 8000

# make paste NAME=figure_name KEY=source_key [REF="Source details"]
paste:
	$(PY) tools/paste_figure.py "$(LECTURE)" "$(NAME)" "$(KEY)" "$(REF)"

# make refs JSON=lecture.json   (import references from a pptext JSON)
refs:
	$(PY) tools/pptext_refs.py "$(LECTURE)" "$(JSON)"

.PHONY: edit slides handout all serve paste refs
