# Convenience targets.  "make help" lists them.
.PHONY: help build quick k8 k9 all paper clean

help:
	@echo "make build   compile src/giuga_enum.c into out/giuga_enum"
	@echo "make quick   validation for k <= 7                 (seconds)"
	@echo "make k8      complete search for k = 8             (about 10 minutes)"
	@echo "make k9      partial search for k = 9              (about 5 minutes)"
	@echo "make all     quick + k8 + k9"
	@echo "make paper   rebuild paper/giuga-spectral-basis.pdf with LuaLaTeX"
	@echo "make clean   remove out/ and LaTeX build files"

build:
	mkdir -p out
	$(CC) -O2 -o out/giuga_enum src/giuga_enum.c -lm

quick k8 k9 all:
	./reproduce.sh $@

paper:
	cd paper && latexmk -lualatex giuga-spectral-basis.tex

clean:
	rm -rf out
	cd paper && rm -f *.aux *.log *.out *.fls *.fdb_latexmk *.xdv *.synctex.gz
