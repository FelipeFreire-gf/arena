# Compilacao do TCC com o latexmk (roda pdflatex, bibtex e makeindex
# quantas vezes forem necessarias).
#
#   make          gera o main.pdf
#   make watch    recompila sozinho a cada arquivo salvo
#   make limpar   apaga os arquivos auxiliares (mantem o PDF)
#   make zerar    apaga os auxiliares e o PDF

MAIN    = main
LATEXMK = latexmk -pdf -interaction=nonstopmode -file-line-error -synctex=1

.PHONY: all pdf watch limpar zerar

all: pdf

pdf:
	$(LATEXMK) $(MAIN).tex

watch:
	$(LATEXMK) -pvc -view=none $(MAIN).tex

limpar:
	latexmk -c $(MAIN).tex
	rm -f $(MAIN).bbl $(MAIN).brf $(MAIN).synctex.gz

zerar: limpar
	latexmk -C $(MAIN).tex
