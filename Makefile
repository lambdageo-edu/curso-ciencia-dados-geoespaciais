.PHONY: serve build

serve:        ## site local em http://127.0.0.1:8000
	mkdocs serve

build:        ## gera o site em site/, falhando em qualquer aviso
	mkdocs build --strict
