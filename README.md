# Métodos dos Elementos Finitos Aplicados à Mecânica dos Materiais

Material interativo da aula de Elementos Finitos, desenvolvido com [marimo](https://marimo.io). O repositório contém o notebook-fonte, os recursos da aula e as exportações para apresentação e leitura.

## Acessar a aula

Depois de habilitar o GitHub Pages usando a pasta `docs/`, os materiais estarão em:

- Slides: `/mefamm_aula_fem/slides/`
- Material de leitura: `/mefamm_aula_fem/handout/`

## Executar localmente

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Para editar o notebook:

```bash
make edit
```

Para gerar os slides e o material de leitura:

```bash
make all
```

Para servir as exportações localmente, em outro terminal:

```bash
make serve
```

Abra `http://localhost:8000/mefamm_aula_fem/slides/` ou `http://localhost:8000/mefamm_aula_fem/handout/`.

Os comandos `make slides` e `make handout` geram cada formato separadamente. `make paste` adiciona figuras à pasta pública da aula; `make refs` importa referências de um JSON do pptext.

## Publicação

As exportações são gravadas em `docs/mefamm_aula_fem/` e versionadas neste repositório. No GitHub, configure **Settings → Pages → Deploy from a branch**, selecionando a branch principal e a pasta `/docs`. Após publicar, substitua os caminhos acima pelo endereço do site do repositório, se desejar.
