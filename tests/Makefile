
result_files = $(wildcard *.result)
pdf_files = $(patsubst %.result,%.pdf,$(result_files))
template = $(shell cat latex_template.tex)

%.pdf: %.result latex_template.tex
	$(shell python3 prep_pdflatex.py $<)
	pdflatex -interaction=nonstopmode -jobname $(basename $@) latex_template_tmp

all: $(pdf_files)
	pdfunite $(pdf_files) test_summary.pdf

clean:
	rm -f *.aux *.log *.pdf latex_template_tmp.tex
