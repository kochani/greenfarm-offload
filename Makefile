.PHONY: install test quick all paper
install:
	python -m pip install -r requirements.txt
test:
	python -m pytest -q
quick:
	python run_all.py --quick && python make_report.py
all:
	python run_all.py && python make_report.py
paper:
	cd paper && pdflatex greenfarm_ieee_final && bibtex greenfarm_ieee_final && pdflatex greenfarm_ieee_final && pdflatex greenfarm_ieee_final
