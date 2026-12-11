# /// script
# dependencies = [
#     "marimo==0.26.1",
#     "numpy",
#     "matplotlib",
#     "scikit-fem",
#     "segno",
#     "markdown",
# ]
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(
    app_title="MEFAMM - Aula FEM",
    layout_file="layouts/mefamm_aula_fem.slides.json",
    css_file="./layouts/custom.css",
    auto_download=["html"],
)


@app.cell(hide_code=True)
def _(np):
    import marimo as mo
    import matplotlib as mpl
    import uuid as _uuid
    import markdown as _markdown


    def matriz_latex(M, nome=None, unidade=None, casas=3, expoente=None):
        """Exibe um array NumPy como matriz LaTeX, com fator 10^n em evidência."""
        M = np.atleast_2d(np.asarray(M, dtype=float))
        escala, prefixo = 1.0, ""
        if np.any(M):
            expoente = int(np.floor(np.log10(np.max(np.abs(M)))))
            if abs(expoente) >= 3:
                escala, prefixo = 10.0**expoente, rf"10^{{{expoente}}}"

        def fmt(v):
            return "0" if v == 0 else f"{v:.{casas}f}".replace(".", "{,}")

        corpo = r" \\ ".join(" & ".join(fmt(v / escala) for v in linha) for linha in M)
        tex = (f"{nome} = " if nome else "") + prefixo + r"\begin{bmatrix}" + corpo + r"\end{bmatrix}"
        if unidade:
            tex += rf"\ \mathrm{{{unidade}}}"
        return mo.md(f"$${tex}$$")

    mo.matrix = matriz_latex

    def vetor_latex(v, nome=None, unidade=None, casas=3, expoente=None, linha=False):
        """Exibe um vetor NumPy como vetor coluna (ou linha) em LaTeX."""
        v = np.asarray(v, dtype=float).ravel()
        M = v[None, :] if linha else v[:, None]
        return matriz_latex(M, nome, unidade, casas, expoente)

    mo.vector = vetor_latex

    def _inline(texto):
        html = _markdown.markdown(texto).strip()
        return html.removeprefix("<p>").removesuffix("</p>")


    class _Notas:
        """Coletor de notas de rodapé de UM slide."""
        def __init__(self, nome=None):
            self.itens = []
            self.uid = nome or _uuid.uuid4().hex[:6]

        def __call__(self, texto):
            self.itens.append(texto)
            i = len(self.itens)
            return (
                f'<sup class="fn"><a id="fnref-{self.uid}-{i}" '
                f'href="#fn-{self.uid}-{i}">{i}</a></sup>'
            )

        def rodape(self):
            if not self.itens:
                return mo.Html("")
            linhas = "<br>".join(
                f'<span id="fn-{self.uid}-{i}">{i}. {_inline(t)} '
                f'<a class="fn-back" href="#fnref-{self.uid}-{i}" '
                f'title="Voltar ao texto">↩</a></span>'
                for i, t in enumerate(self.itens, 1)
            )
            return mo.Html(f'<div class="rodape">{linhas}</div>')


    def notas(nome=None):
        return _Notas(nome)

    nt = notas()
    return mo, mpl, nt


@app.cell
def _(mo):
    import uuid as _uuid


    # --- Cabeçalhos por parte da aula: (faixa, régua/barra vertical) ---
    INTRO   = ("#2fcbff", "#2374ff")   # 1.x  Introdução: "O caminho das pedras", 1.1 ACC, 1.2 Objetivos, 1.3 Contextualização
    DEV     = ("#e9ffd7", "#34aa66")   # 2.x  Desenvolvimento: 2.1 a 2.4 (revisão, propriedades, ensaios, mecanismos de falha)
    PERS    = ("#ffeb93", "#9acd31")   # 3.1  Personalidade da aula (Robert Hooke)
    SINTESE = ("#ee79e8", "#7f27e0")   # 3.2  Síntese da aula
    REFS    = ("#d9d9d9", "#737373")   # 3.4  Referências bibliográficas & Tema dos slides
    # 3.3  Sinopse da próxima aula: não vi a cor desse slide, falta definir

    # --- Caixas de conteúdo: (fundo, borda) ---
    CAIXA_LARANJA = ("#fff0c5", "#ffc000")
    CAIXA_VERDE   = ("#deeed4", "#65a33e")
    CAIXA_VERMELHA = ("#fdb6a9", "#ff0000")
    CAIXA_AZUL    = ("#d5dff1", "#7f27e0")
    CAIXA_LIMA    = ("#f4ffb7", "#f7f200")
    # A caixa cinza/preta do 4º objetivo (1.2) não foi amostrada

    def secao(numero, titulo, icone="", cor="#ecffdc", regua="#34aa66", embaixo=False):
        """Cabeçalho de slide.
        icone : qualquer glifo (cole o caractere ou use "\\uf1da")
        cor   : cor da faixa (qualquer cor CSS)
        regua : cor da régua inferior e da barra vertical do slide
        """
        uid = _uuid.uuid4().hex[:6]
        cls = f"sh sh-{uid}" + (" rodape" if embaixo else "")
        barra = "" if embaixo else (
            f'[data-testid="slide-scroll-container"] > div:has(.sh-{uid}) '
            f'{{ border-left: 12px solid {regua}; }}'
        )
        return mo.Html(
            f"<style>.sh-{uid} {{ --bg: {cor}; --rule: {regua}; }} {barra}</style>"
            f'<div class="{cls}" role="heading" aria-level="2">'
            f'<span class="sh-ico">{icone}</span><span>{numero} {titulo}</span></div>'
        )


    def slide(cab, *partes, embaixo=False):
        return mo.vstack([*partes, cab] if embaixo else [cab, *partes])

    return DEV, INTRO, PERS, SINTESE, secao, slide


@app.cell
def _(mo):
    def _logo(nome, descricao=""):
        return f'<img src="./public/logos/{nome}" alt="{descricao}">'

    def _qr(qr):
        """None -> caixa vazia; "https://..." -> QR gerado (segno); arquivo -> imagem em public/logos."""
        if not qr:
            return ""
        if str(qr).startswith(("http://", "https://")):
            import segno
            return segno.make(qr, error="m").svg_inline(scale=8, border=1, dark="#001e55", omitsize=True)
        return _logo(qr)

    def _moldura(titulo_html, data, disciplina, autor, extra=""):
        return mo.Html(f"""
        <div class="capa">
          <div class="logo-esq">{_logo("ufscar.png", "UFSCar")}</div>
          <div class="cab">Universidade Federal de São Carlos (UFSCar)<br>
            Programa de Pós-Graduação em Ciência e Engenharia de Materiais (PPGCEM)<br>{disciplina}</div>
          <div class="logo-dir">{_logo("ppgcem.png", "PPGCEM")}</div>
          <div class="regua r1"></div>
          <div class="titulo"><span>{titulo_html}</span></div>
          <div class="regua r2"></div>
          {extra}
          <div class="autor">{autor}</div>
          <div class="data">{data}</div>
        </div>""")

    DISCIPLINA = "CEM-184 Métodos dos Elementos Finitos Aplicados à Mecanica dos Materiais"
    AUTOR = "Prof. Dr. Murilo Henrique Moreira"

    def capa(aula, titulo, data, disciplina=DISCIPLINA, autor=AUTOR,
             qr=None, qr_legenda="Acompanhe os slides por aqui"):
        vazio = "" if qr else " vazio"
        caixa = (f'<div class="qr"><div class="qr-caixa{vazio}">{_qr(qr)}</div>'
                 f'<div class="qr-legenda">{qr_legenda}</div></div>')
        return _moldura(f"Aula {aula}: <em>{titulo}</em>", data, disciplina, autor, caixa)

    def encerramento(texto="Muito obrigado!", data="", disciplina=DISCIPLINA, autor=AUTOR):
        return _moldura(texto, data, disciplina, autor)


    capa("Final", "Fundamentos dos Elementos Finitos", "02/2026",
         qr="https://murilohmoreira.github.io/aula_MEFAMM_FEM/mefamm_aula_fem/slides/")
    return (encerramento,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(rf"""
    # **👋 Bem-vind@!**

    Esses slides **não são normais...** 🪄
    """)


@app.cell
def _(mo):
    mo.md(rf"""
    Eles são feitos a partir de um **[ marimo notebook](https://docs.marimo.io)**.
    Nele, podemos ** rodar Python**, ** visualizar gráficos**, ** escrever textos** e **󰿈 equações matemáticas**, tudo em um único ** documento interativo**.
    """)


@app.cell
def _(mo):
    mo.md(rf"""
    A ideia desse documento é apresentar os **fundamentos** do **método dos elementos finitos** a partir da perspectiva da **mecânica dos sólidos**. Nessa aula **<u>não vamos nos aprofundar no Python</u>**, mas logicamente, podemos acessar e rodar alguns códigos durante a aula.
    """)


@app.cell
def _(mo):
    mo.md(rf"""
    Existem várias formas de abordar o método dos elementos finitos (como o _cálculo variacional_ ou o _princípio dos trabalhos virtuais_), mas nesta _aula_, vamos focar em uma abordagem **prática**, utilizando exemplos simples para ilustrar os conceitos **fundamentais**.
    """)


@app.cell
def _(mo):
    mo.md(rf"""
    A ideia é olhar um pouco para o que acontece por _trás da cortina_ do **ABAQUS**, para entender como ele resolve os problemas matemáticos e melhorar a nossa compreensão do método dos elementos finitos.
    """)


@app.cell
def _(mo, nt):
    mo.md(rf"""
    Esse documento serve tanto como _guia de aula_ como _material de estudo_ e _referência_, para qualquer **dúvida** ou **sugestão** **[clique aqui!](https://github.com/MuriloHMoreira/aula_MEFAMM_FEM/issues/new){nt("Esse link aponta para uma página que cria um novo _issue_ no repositório onde esse material está salvo. Pense que é um fórum, onde cada _issue_ é um novo tema.")}**

    **Boa aula/leitura e bons estudos!**
    """)


@app.cell
def _(nt):
    nt.rodape()


@app.cell(hide_code=True)
def _(mo):
    import matplotlib.pyplot as _plt
    import matplotlib.tri as _mtri
    from matplotlib.path import Path as _Path
    from matplotlib.colors import LinearSegmentedColormap as _LSC
    import numpy as _np

    # Slide cover: 2D triangular mesh of a 'potato' domain with highlighted nodes.
    _rng = _np.random.default_rng(7)

    # ---------- 1. Potato boundary (Fourier-perturbed ellipse) ----------
    _th = _np.linspace(0, 2 * _np.pi, 4000, endpoint=False)
    _rad = _np.ones_like(_th)
    for _k, _a, _ph in [(2, 0.10, 0.3), (3, 0.08, 1.1), (4, 0.045, 2.0), (5, 0.03, 0.7), (7, 0.015, 1.9)]:
        _rad += _a * _np.cos(_k * _th + _ph)
    _bx, _by = 1.6 * _rad * _np.cos(_th), 1.0 * _rad * _np.sin(_th)
    _poly = _Path(_np.column_stack([_bx, _by]))

    # Target element size: refined around a "hot spot" (makes the mesh look richer)
    _hot = _np.array([0.55, 0.2])
    def _h(x, y):
        d = _np.hypot(x - _hot[0], y - _hot[1])
        return 0.035 + 0.075 * (1 - _np.exp(-(d / 0.6) ** 2))

    # ---------- 2. Boundary nodes spaced by h ----------
    _seg = _np.hypot(_np.diff(_bx, append=_bx[0]), _np.diff(_by, append=_by[0]))
    _hb = _h(_bx, _by)
    _m = _np.concatenate([[0], _np.cumsum(_seg / _hb)])[:-1]
    _nb = int(_m[-1] + _seg[-1] / _hb[-1])
    _idx = _np.searchsorted(_m, _np.linspace(0, _m[-1], _nb, endpoint=False))
    _B = _np.column_stack([_bx[_idx], _by[_idx]])

    # ---------- 3. Interior nodes: graded Poisson-disk sampling ----------
    _cand = _np.column_stack([_rng.uniform(_bx.min(), _bx.max(), 80000),
                              _rng.uniform(_by.min(), _by.max(), 80000)])
    _cand = _cand[_poly.contains_points(_cand)]
    _P = _B.copy()
    for _c in _cand:
        if _np.min(_np.hypot(*(_P - _c).T)) > 0.9 * _h(*_c):
            _P = _np.vstack([_P, _c])

    # ---------- 4. Delaunay, mask outside, smooth, re-triangulate ----------
    def _triangulate(P):
        t = _mtri.Triangulation(P[:, 0], P[:, 1])
        keep = _poly.contains_points(P[t.triangles].mean(1))
        return _mtri.Triangulation(P[:, 0], P[:, 1], t.triangles[keep])

    _T = _triangulate(_P)
    for _ in range(8):  # Laplacian smoothing of interior nodes
        _e = _T.edges
        _acc = _np.zeros_like(_P)
        _cnt = _np.zeros(len(_P))
        _np.add.at(_acc, _e[:, 0], _P[_e[:, 1]]); _np.add.at(_cnt, _e[:, 0], 1)
        _np.add.at(_acc, _e[:, 1], _P[_e[:, 0]]); _np.add.at(_cnt, _e[:, 1], 1)
        _P[_nb:] = 0.5 * _P[_nb:] + 0.5 * (_acc / _np.maximum(_cnt, 1)[:, None])[_nb:]
        _T = _triangulate(_P)

    # Smooth scalar field just for colour
    _x, _y = _P[:, 0], _P[:, 1]
    _z = (_np.exp(-((_x - _hot[0]) ** 2 + (_y - _hot[1]) ** 2) / 0.35)
          + 0.25 * _np.sin(2.2 * _x) * _np.cos(2.8 * _y))

    # ---------- 5. Draw ----------
    _BG = "white"
    _cmap = _LSC.from_list("potato", ["#16324f", "#1f6f8b", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"])
    _fig = _plt.figure(figsize=(12, 4), dpi=150, facecolor=_BG)
    _ax = _fig.add_axes([0, 0, 1, 1])
    _ax.set_facecolor(_BG)

    _ax.tripcolor(_T, _z, cmap=_cmap, shading="gouraud", alpha=0.9, zorder=1)
    _ax.triplot(_T, color="white", lw=0.4, alpha=0.6, zorder=2)
    _ax.plot(_np.append(_bx, _bx[0]), _np.append(_by, _by[0]), color="white", lw=1.2, alpha=0.9, zorder=3)
    _ax.scatter(_x, _y, s=22, color="#ffd166", alpha=0.25, lw=0, zorder=4)              # glow
    _ax.scatter(_x, _y, s=6, color="#fff6d6", edgecolor="#c2410c", linewidth=0.4, zorder=5)
    _ax.scatter(*_B.T, s=12, color="#e76f51", edgecolor="white", linewidth=0.4, zorder=6)  # boundary nodes

    _ax.set_aspect("equal")
    _ax.set_xlim(-2.3, 2.3)            # mesh on the right, room for a title on the left
    _ax.set_ylim(-1.175, 1.275)        # 16:9 window
    _ax.axis("off")

    mo.vstack([mo.md(r"""
    # 1. Introdução ao método dos elementos finitos
    """),
    mo.center(_fig)])


@app.cell
def _():
    from skfem import Basis, BilinearForm, ElementLineP1, LinearForm, MeshLine, asm, condense, solve  # Elementos finitos
    from matplotlib import pyplot as plt  # Gráficos
    import numpy as np  # Cálculos numéricos

    return (
        Basis,
        BilinearForm,
        ElementLineP1,
        LinearForm,
        MeshLine,
        asm,
        condense,
        np,
        plt,
        solve,
    )


@app.cell
def _(INTRO, secao):
    h1 = secao("1.1", "A aproximação de funções pelo método dos elementos finitos", "󰾞", *INTRO)
    return (h1,)


@app.cell
def _(h1, mo, slide):
    mo.vstack([slide(h1),
               mo.md(r"""
    O método dos elementos finitos divide o domínio em um conjunto de **elementos**, que juntos formam a malha.
    """)])


@app.cell
def _(mo, np, plt):


    # Plot de um elemento triangular e um elemento de linha para comparação mostrando nós e elementos

    _fig, _axs = plt.subplots(1, 2, figsize=(10, 4))

    # Elemento triangular
    triangular = np.array([[0, 0], [1, 0], [0, 1]])
    _axs[0].fill(triangular[:, 0], triangular[:, 1], facecolor='dodgerblue', edgecolor='k', zorder=2)
    _closed = np.vstack([triangular, triangular[0]])          # repete o primeiro ponto
    _axs[0].plot(_closed[:, 0], _closed[:, 1], '-', color='k', lw=1)
    _axs[0].plot(triangular[:, 0], triangular[:, 1], 'o', color='orangered', markersize=8)
    for _i, (_x, _y) in enumerate(triangular):
        _axs[0].text(_x, _y + 0.05, f'Nó {_i}', ha='center', color='orangered')
    _axs[0].set_title('Elemento Triangular (2D)')
    _axs[0].set_xlim(-0.2, 1.2)
    _axs[0].set_ylim(-0.2, 1.2)
    _axs[0].set_xlabel('x')
    _axs[0].set_ylabel('y')

    # Elemento de linha
    line = np.array([[0, 0], [1, 0]])
    _axs[1].plot(line[:, 0], line[:, 1], '-', color='k', lw=2, markersize=8)
    _axs[1].plot(line[:, 0], line[:, 1], 'o', color='orangered', lw=2, markersize=8)
    for _i, (_x, _y) in enumerate(line):
        _axs[1].text(_x, _y + 0.05, f'Nó {_i}', ha='center', color='orangered')
    _axs[1].set_title('Elemento de Linha (1D)')
    _axs[1].set_xlim(-0.2, 1.2)
    _axs[1].set_ylim(-0.2, 0.2)
    _axs[1].set_xlabel('x')
    for _ax in _axs:
        _ax.set_aspect('equal')
        _ax.grid(ls=':', zorder=0)


    grafico_elementos = mo.vstack([
        mo.md(r"""
              Cada **elemento** é delimitado por **nós** em seus **vértices**:
              """),
        mo.center(_fig),
    ])
    grafico_elementos
    return (grafico_elementos,)


@app.cell
def _(grafico_elementos, mo):
    # Garante que o fragmento do gráfico seja registrado antes do texto no export WASM.
    _ = grafico_elementos
    mo.md(r"""
    O nó é o ponto de conexão entre os elementos vizinhos. Veremos também que os **nós são cruciais** para o funcionamento do método dos elementos finitos.
    """)


@app.cell
def _(h1, mo, slide):
    mo.vstack(
        [
            slide(h1),
            mo.md(r"""
                O método dos elementos finitos é uma metodologia de <b><u>aproximação</u></b>.
                """),
        ]
    )


@app.cell
def _(mo):
    mo.md(r"""
    O FEM aproxima uma função desconhecida (por exemplo a função de deslocamentos, $u$) por uma combinação de **funções mais  simples**, chamadas _funções de forma_ ou _funções base_.
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Para uma malha com $N$ nós, a aproximação é contínua e linear por partes:

    $$
    u(x) \approx u_h(x) = \sum_{i=0}^{N-1} u_i \phi_i(x) \tag{1}
    $$
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Os coeficientes $u_i$ são os valores nodais da aproximação $u_h$, isto é, $u_i=u_h(x_i)$. Eles aproximam os valores da solução desconhecida nos nós.
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Já $\phi_i$ representa as **funções de forma**, elas são as funções mais simples que simplificam a representação da função real $u(x)$.
    """)


@app.cell
def _(mo):
    mo.md(r"""
    <br>
    <br>
    <br>
    <br>
    **Nota:** Nós usaremos índices iniciados em zero, _como no Python_; no **Abaqus e em seus manuais**, os nós e os elementos são numerados a partir de 1.
    """)


@app.cell
def _(mo):
    n_malha_interativa = mo.ui.slider(
        start=1,
        stop=10,
        step=1,
        value=1,
        show_value=True,
        label="Número de elementos: ",
    )
    return (n_malha_interativa,)


@app.cell
def _(h1, mo, n_malha_interativa, np, plt, slide):
    _n = n_malha_interativa.value
    _nos = np.linspace(0, 5, _n + 1)
    _fig, _ax = plt.subplots(figsize=(9, 2.5), dpi=100)
    for _i in range(_n):
        _ax.plot(_nos[_i:_i + 2], [0, 0], color=f'C{_i}', lw=3)
        _ax.text((_nos[_i] + _nos[_i + 1]) / 2, 0.04, "E"+str(_i),
                 ha='center', color=f'C{_i}')
    _ax.plot(_nos, np.zeros_like(_nos), 'o', color='orangered', ms=8, zorder=10)
    for _i, _no in enumerate(_nos):
        _ax.text(_no, -0.06, "Nó " + str(_i), ha='center', color='orangered')
    _ax.set(xlabel='$x$', yticks=[], ylim=(-0.15, 0.15))
    _ax.grid(ls=':')
    _fig.tight_layout()
    mo.vstack([slide(h1),
        mo.md("Antes de continuar com a aproximação, vamos ver a malha representada abaixo, ela possui **5 elementos de linha** e **6 nós**."),
        mo.md("Os números em vermelho identificam os nós; os demais, os elementos."),
        mo.center(mo.mpl.interactive(_fig)),
        mo.md("Observe que para esse caso, temos sempre 1 nó a mais que o número de elementos, ou seja, para **n** elementos, temos **n+1** nós."),
        mo.md("Veja como isso muda conforme alteramos o número de elementos:"),
        mo.center(n_malha_interativa),
    ])


@app.cell(hide_code=True)
def _(h1, mo, slide):
    mo.vstack(
        [
            slide(h1),
            mo.md(r"""
                     Vamos agora considerar o elemento de **linha** (por ser unidimensional) **linear**:
                     """),
        ]
    )


@app.cell(hide_code=True)
def _(mo):
    no_chapeu = mo.ui.slider(
        start=0, stop=5, step=1, value=3, show_value=True, label="Nó selecionado: "
    )
    return (no_chapeu,)


@app.cell
def _(mo):
    mo.md(r"""
    $$
    \phi_i(x) =
    \begin{cases}
    \dfrac{x-x_{i-1}}{x_i-x_{i-1}}, & x \in [x_{i-1},x_i],\\
    \dfrac{x_{i+1}-x}{x_{i+1}-x_i}, & x \in [x_i,x_{i+1}],\\
    0, & \text{caso contrário}.
    \end{cases} \tag{2}
    $$
    """)


@app.cell
def _(mo, no_chapeu, np, plt):
    def phi_i(i, x, nos):
            '''
            Função de forma do elemento de linha linear (função chapéu).

            Parâmetros
            ----------
            i : int
                Índice do nó (0, 1, ..., N-1) relativo à função de forma avaliada.
            x : array_like
                Ponto(s) onde a função de forma será avaliada.
            nos : array_like
                Coordenadas dos nós da malha: nos[0] é o primeiro nó.

            Retorna
            -------
            phi_val : ndarray
                Valor(es) da função de forma no(s) ponto(s) x.
            '''
            N = len(nos)
            if not 0 <= i < N:
                raise ValueError(f'Índice de nó inválido: i = {i}. Use 0 <= i <= {N - 1}.')

            x = np.asarray(x, dtype=float)
            phi_val = np.zeros_like(x)                 # caso contrário: 0
            x_i = nos[i]                               # x_i

            if i > 0:                                  # o primeiro nó não tem lado esquerdo
                x_i_menos_1 = nos[i - 1]               # x_{i-1}
                lado_esq = (x >= x_i_menos_1) & (x <= x_i)       # se x ∈ [x_{i-1}, x_i]
                phi_val[lado_esq] = (x[lado_esq] - x_i_menos_1) / (x_i - x_i_menos_1)

            if i < N - 1:                              # o último nó não tem lado direito
                x_i_mais_1 = nos[i + 1]                # x_{i+1}
                lado_dir = (x >= x_i) & (x <= x_i_mais_1)        # se x ∈ [x_i, x_{i+1}]
                phi_val[lado_dir] = (x_i_mais_1 - x[lado_dir]) / (x_i_mais_1 - x_i)

            return phi_val

    nos = [0, 1, 2, 3, 4, 5]  # Define os nós do elemento
    malha = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]  # Define a malha de elementos finitos
    x = np.linspace(0, 5, 101)  # Cria um array de 101 pontos entre 0 e 5

    _i = no_chapeu.value
    _fig, _ax = plt.subplots(figsize=(7.75, 2.75))
    for _j in range(len(nos)):
        _ax.plot(x, phi_i(_j, x, nos), color='lightgray', lw=1)
    _ax.plot(x, phi_i(_i, x, nos), color='C0', lw=3, label=fr'$\phi_{_i}$')
    _ax.plot(nos, phi_i(_i, np.array(nos), nos), 'o', color='orangered', zorder=5)
    _ax.set(xlabel='$x$', ylabel=fr'$\phi_{_i}(x)$', ylim=(-0.1, 1.15))
    _ax.set_xticks(nos)

    # Adicionar label nos elementos anterior e posterior ao nó selecionado

    if _i > 0:
        _ax.add_patch(plt.Rectangle((nos[_i] - 1, -0.1), 1, 1.25, color='dodgerblue', alpha=0.3))
        _ax.annotate(f'Elemento {_i-1}', xy=(0.5*(nos[_i-1]+nos[_i]), 1.03), ha='center', color='k')

    if _i < len(nos) - 1:
        _ax.add_patch(plt.Rectangle((nos[_i], -0.1), 1, 1.25, color='dodgerblue', alpha=0.3))
        _ax.annotate(f'Elemento {_i}', xy=(0.5*(nos[_i]+nos[_i+1]), 1.03), ha='center', color='k')


    _ax.grid(ls=':')
    _ax.legend()
    _fig.tight_layout()
    _valores = ", ".join(
        rf"$\phi_{_i}(x_{{{_j}}})={_valor:.0f}$"
        for _j, _valor in enumerate(phi_i(_i, np.array(nos), nos))
    )
    mo.vstack([
        mo.md("Cada nó tem uma função de forma associada a ele, e seu valor só é diferente de zero nos seus elementos vizinhos:"),
        mo.center(no_chapeu),
        mo.hstack([mo.mpl.interactive(_fig), mo.md(_valores)]),
    ])
    return nos, phi_i, x


@app.cell
def _(h1, mo, slide):
    mo.vstack(
        [
            slide(h1),
            mo.md(r"""
                     Cada função de forma linear tem suporte local: ela é diferente de zero apenas nos elementos adjacentes ao nó.
                     """),
        ]
    )


@app.cell
def _(mo):
    mo.md(r"""
    Nos extremos existe apenas o ramo correspondente ao elemento adjacente. Essas funções são chamadas de **funções chapéu** e satisfazem a propriedade nodal:

    $$
    \phi_i(x_j) = \begin{cases}1, & i=j,\\ 0, & i\ne j.\end{cases} \tag{3}
    $$

    **Vale reforçar!** O elemento é de **linha**, por ser unidimensional, e **linear**, porque suas funções de forma são polinômios de primeiro grau em cada elemento.
    """)


@app.cell(hide_code=True)
def _(h1, mo, plt, slide, x):
    def f(x):
        '''
        Função a ser aproximada.

        Parâmetros
        ----------
        x : array_like
            Ponto(s) onde a função será avaliada.

        Retorna
        -------
        f_val : ndarray
            Valor(es) da função no(s) ponto(s) x.
        '''
        return 3 * x



    _fig = plt.figure()
    plt.plot(x, f(x), c='black', lw=2, label='f(x) = 3x')  # Plota a função f(x)
    plt.ylabel(r'$f(x)$')  # Define o rótulo do eixo y
    plt.xlabel(r'$x$')  # Define o rótulo do eixo x
    plt.grid(ls=':')


    mo.vstack([slide(h1), mo.md(r"""
    Agora vamos usar as funções de forma para aproximar a função representada abaixo, $f(x) = 3 \ x$:
    """), mo.center(_fig)])
    return (f,)


@app.cell
def _(h1, mo, slide):
    mo.vstack([slide(h1), mo.md(r"""
    Vamos começar olhando apenas para o primeiro elemento, definido entre os nós 0 e 1.
    """)])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A função de forma do nó 0 é $\phi_0$ e a função de forma do nó 1 é $\phi_1$.

    Vamos ver todas elas juntas no mesmo gráfico:
    """)


@app.cell
def _(f, mo, nos, phi_i, plt, x):
    _fig = plt.figure()
    plt.plot(x, f(x), c='black', lw=2, label='f(x) = 3x')  # Plota a função f(x)
    plt.plot(x, phi_i(0, x, nos), c='C0', lw=2, label='$\\phi_0(x)$')
    plt.plot(x, phi_i(1, x, nos), c='C1', lw=2, label='$\\phi_1(x)$')

    plt.ylabel(r'$f(x)$')  # Define o rótulo do eixo y
    plt.xlabel(r'$x$')  # Define o rótulo do eixo x
    plt.grid(ls=':')
    plt.legend()
    mo.center(_fig)


@app.cell(hide_code=True)
def _(h1, mo, slide):
    mo.vstack([slide(h1), mo.md(r"""
    Será que conseguimos alguma combinação linear dessas funções de forma que se aproxime da função $f(x) = 3 \ x$?

    $$
    f(x) \approx f_h(x) = a_0 \phi_0(x) + a_1 \phi_1(x) \tag{4}
    $$
    """)])


@app.cell
def _(phi_i):
    def f_h_local(x, a_0, a_1, nos):
        '''
        Aproximação da função f(x) usando funções de forma.

        Parâmetros
        ----------
        x : array_like
            Ponto(s) onde a aproximação será avaliada.
        a_0 : float
            Coeficiente associado à função de forma φ₀(x).
        a_1 : float
            Coeficiente associado à função de forma φ₁(x).

        nos : array_like
            Coordenadas dos nós da malha.

        Retorna
        -------
        f_h_val : ndarray
            Valor(es) da aproximação no(s) ponto(s) x.
        '''
        return a_0 * phi_i(0, x, nos) + a_1 * phi_i(1, x, nos)

    return (f_h_local,)


@app.cell
def _(mo):
    a_0_interativo = mo.ui.slider(
        start=-1, stop=2, step=0.1, value=1, show_value=True, label="Coeficiente a₀", debounce=True
    )
    a_1_interativo = mo.ui.slider(
        start=-1, stop=5, step=0.1, value=1, show_value=True, label="Coeficiente a₁", debounce=True
    )
    return a_0_interativo, a_1_interativo


@app.cell(hide_code=True)
def _(
    a_0_interativo,
    a_1_interativo,
    f,
    f_h_local,
    mo,
    nos,
    np,
    phi_i,
    plt,
    x,
):

    _x = np.linspace(nos[0], nos[-1], 101)
    # A diferença é linear no elemento; seu valor absoluto é máximo em uma extremidade.
    _extremos = np.array([nos[0], nos[1]])
    _erro_maximo = np.max(np.abs(f(_extremos) - f_h_local(_extremos, a_0_interativo.value, a_1_interativo.value, nos)))
    _acertou_0 = np.isclose(a_0_interativo.value, f(nos[0]), rtol=0, atol=1e-9)
    _acertou_1 = np.isclose(a_1_interativo.value, f(nos[1]), rtol=0, atol=1e-9)
    _valor_0 = f"$a_0 = {a_0_interativo.value:.1f}$"
    _valor_1 = f"$a_1 = {a_1_interativo.value:.1f}$"
    if _acertou_0:
        _valor_0 = f"**{_valor_0}**"
    if _acertou_1:
        _valor_1 = f"**{_valor_1}**"

    _fig, _ax = plt.subplots(figsize=(8, 3.75))
    _ax.plot(_x, f(_x), color='black', lw=2, label='$f(x) = 3x$')
    _ax.plot(x, phi_i(0, x, nos), c='C0', lw=2, label='$\\phi_0(x)$')
    _ax.plot(x, phi_i(1, x, nos), c='C1', lw=2, label='$\\phi_1(x)$')

    _ax.plot(_x, f_h_local(_x, a_0_interativo.value, a_1_interativo.value, nos), color='darkorange', lw=2, ls='--', label='$f_h(x)$')
    _ax.set(xlabel='$x$', ylabel='$f(x)$', title='Primeiro elemento: nós 0 e 1')
    _ax.grid(ls=':')
    _ax.legend()
    _fig.tight_layout()
    _mensagem = "**BINGO! Bateu em cima!**" if _acertou_0 and _acertou_1 else ""
    mo.vstack([
        mo.md("**Experimente:** Ajuste os coeficientes para encontrar a melhor aproximação de $f(x)=3x$ "
              "no primeiro elemento."),
        mo.hstack([mo.mpl.interactive(_fig), 
                   mo.vstack([mo.md(fr"$f(x) \approx f_h(x) = {a_0_interativo.value} \phi_0(x) + {a_1_interativo.value} \phi_1(x)$"), a_0_interativo, a_1_interativo, mo.md(f"{_valor_0} &nbsp; | &nbsp; {_valor_1}  \n"
              f"Erro absoluto máximo no elemento: **{_erro_maximo:.3f}**  \n{_mensagem}")])]),
    ])


@app.cell
def _(h1, mo, slide):
    mo.vstack([slide(h1), mo.md(r"""
    Vamos usar a mesma regra (usar o valor do nó como coeficiente da função de forma) para aproximar a função $f(x) em todo o domínio:

    $$
    f_h(x)= 0 \ \phi_0(x) + 3 \ \phi_1(x) + 6 \ \phi_2(x) + 9 \ \phi_3(x) + 12 \ \phi_4(x) + 15 \ \phi_5(x) = \sum_{i=0}^{5} f(x_i)\phi_i(x) \tag{5}
    $$
    """)])


@app.cell
def _(mo):
    a_2_interativo = mo.ui.slider(
        start=4, stop=8, step=0.1, value=6, show_value=True, label="Coeficiente $a_2$", debounce=True
    )

    a_3_interativo = mo.ui.slider(
        start=7, stop=11, step=0.1, value=9, show_value=True, label="Coeficiente $a_3$", debounce=True
    )

    a_4_interativo = mo.ui.slider(
        start=10, stop=14, step=0.1, value=12, show_value=True, label="Coeficiente $a_4$", debounce=True
    )

    a_5_interativo = mo.ui.slider(
        start=13, stop=17, step=0.1, value=15, show_value=True, label="Coeficiente $a_5$", debounce=True
    )
    return a_2_interativo, a_3_interativo, a_4_interativo, a_5_interativo


@app.cell
def _(
    a_0_interativo,
    a_1_interativo,
    a_2_interativo,
    a_3_interativo,
    a_4_interativo,
    a_5_interativo,
    f,
    mo,
    nos,
    np,
    phi_i,
    plt,
    x,
):
    def f_hs(x, a_s, nos):
        '''
        Aproximação da função f(x) usando funções de forma.

        Parâmetros
        ----------
        x : array_like
            Ponto(s) onde a aproximação será avaliada.
        a_s : array_like
            Coeficientes associados às funções de forma de todos os nós.
        nos : array_like
            Coordenadas dos nós da malha.

        Retorna
        -------
        f_h_val : ndarray
            Valor(es) da aproximação no(s) ponto(s) x.
        '''

        for i, a_i in enumerate(a_s):
            if i == 0:
                f_h_val = a_i * phi_i(i, x, nos)
            else:
                f_h_val += a_i * phi_i(i, x, nos)

        return f_h_val

    _x = np.linspace(nos[0], nos[-1], 101)

    _fig, _ax = plt.subplots(figsize=(8, 3.75))
    _ax.plot(_x, f(_x), color='black', lw=2, label='$f(x) = 3x$')
    _ax.plot(x, phi_i(0, x, nos), c='C0', lw=2, label='$\\phi_0(x)$')
    _ax.plot(x, phi_i(1, x, nos), c='C1', lw=2, label='$\\phi_1(x)$')

    plt.plot(x, f_hs(x, [a_0_interativo.value, a_1_interativo.value, a_2_interativo.value, a_3_interativo.value, a_4_interativo.value, a_5_interativo.value], nos), '--o', markevery=20, c='goldenrod', lw=2, ls='--', label='$f_h(x)$')
    _ax.set(xlabel='$x$', ylabel='$f(x)$', title='Primeiro elemento: nós 0 e 1')
    _ax.grid(ls=':')
    _ax.legend()
    _fig.tight_layout()
    mo.vstack([
        mo.hstack([mo.mpl.interactive(_fig), 
                   mo.vstack([a_0_interativo, a_1_interativo, a_2_interativo, a_3_interativo, a_4_interativo, a_5_interativo])]),
    ])
    return (f_hs,)


@app.cell
def _(h1, mo, slide):
    mo.vstack([slide(h1), mo.md(r"""
    Assim, vemos que para aproximar a função $f(x) = 3 \ x$ no domínio $x \in [0, 5]$ com o método dos elementos finitos, utilizando funções de forma de linha lineares, podemos usar os valores da função original nos nós da malha como coeficientes das funções de forma!
    """)])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Logo, para obter a resposta em qualquer ponto do domínio representado pela malha (**incluindo fora dos nós!**), basta:
    """)


@app.cell
def _(mo):
    mo.md(r"""
    1. Definir a malha de elementos finitos, com os nós e elementos.
    """)


@app.cell
def _(mo):
    mo.md(r"""
    2. Avaliar a função original nos nós da malha, obtendo os coeficientes
    """)


@app.cell
def _(mo):
    mo.md(r"""
    3. Avaliar a função de aproximação $f_h(x)$ em qualquer ponto do domínio
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Essa é a interpolação nodal de uma função conhecida com elementos de linha lineares.
    """)


@app.cell
def _(mo):
    mo.md(r"""
    <br>
    **Mas e se não conhecermos a função original?**
    (_Voltaremos a esse ponto..._)
    """)


@app.cell
def _(INTRO, mo, secao, slide):
    h2 = secao("1.2", "Interpolação de uma função não linear", "󰾧", *INTRO)

    mo.vstack([slide(h2), mo.md(r"""
    Para $f(x)=x^2$, a interpolação é exata nos nós, mas não entre eles.
    """)])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Isso ocorre pois as funções de forma são lineares, enquanto a função que queremos aproximar é quadrática.
    """)


@app.cell
def _(mo):
    n_el_interativo = mo.ui.slider(
        start=1, stop=20, step=1, value=1, show_value=True, label="Número de Elementos:", debounce=True
    )
    return (n_el_interativo,)


@app.cell
def _(f_hs, mo, n_el_interativo, np, plt):
    _fig = plt.figure(figsize=(10, 4.5))
    x_avaliacao = np.linspace(0, 1, 1001)  # Pontos comuns para comparar os erros
    f_exata = x_avaliacao**2
    plt.plot(x_avaliacao, f_exata, 'k', label='$f(x)=x^2$', lw=2)
    nos_interp = np.linspace(0, 1, n_el_interativo.value + 1)
    f_interp = f_hs(x_avaliacao, nos_interp**2, nos_interp)
    plt.plot(x_avaliacao, f_interp, '--', markevery=15, label=f'{n_el_interativo.value} elementos', lw=2, alpha=1, c='goldenrod')
    plt.plot(nos_interp, nos_interp**2, 'o', color='dodgerblue', label='Nós')

    plt.xlabel('$x$'); plt.ylabel('$f(x)$')

    plt.grid(ls=':')

    mo.vstack([mo.md(r"""
     Observe:
    """), mo.center(mo.mpl.interactive(_fig)), mo.center(n_el_interativo)])


@app.cell
def _(INTRO, mo, secao, slide):
    h3 = secao("1.3", "A representação da função de forma nos espaços global (físico) e local (de referência/paramétrico)", "󰾧", *INTRO)

    mo.vstack([slide(h3), mo.md(r"""
    No sistema global, cada função chapéu é definida em relação às coordenadas de toda a malha.
    """)])
    return (h3,)


@app.cell
def _(mo):
    mo.md(r"""
    Para trabalhar elemento por elemento, consideramos um elemento entre $x_a$ e $x_b$, de comprimento $L_e=x_b-x_a$, e definimos a coordenada local $X$:

    $$
    X=x-x_a, \qquad 0\leq X\leq L_e \tag{6}
    $$
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Nesse elemento, as funções locais dos nós inicial e final são:

    $$
    \widetilde{\phi}_0(X)=1-\frac{X}{L_e}, \qquad
    \widetilde{\phi}_1(X)=\frac{X}{L_e} \tag{7}
    $$
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Assim, independentemente da posição global do elemento, a primeira função decresce de 1 a 0 e a segunda cresce de 0 a 1. Com a coordenada adimensional $\xi=X/L_e$, o elemento de referência ocupa o intervalo $[0,1]$.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    É aí também que mora a lógica que utilizaremos para deduzir o método dos elementos finitos a partir da perspectiva da mecânica dos sólidos.
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Nós vamos olhar para o que acontece com o deslocamento nos nós de um único elemento, e depois vamos ver como podemos montar a solução global a partir das soluções locais de cada elemento.
    """)


@app.cell(hide_code=True)
def _(mo):
    elemento_coordenadas = mo.ui.slider(
        start=0, stop=4, step=1, value=1, show_value=True, label="Elemento Selecionado: ", debounce=True
    )
    xi_coordenadas = mo.ui.slider(
        start=0, stop=1, step=0.05, value=0.5, show_value=True,
        label="Posição no elemento ξ: ", debounce=True
    )
    return elemento_coordenadas, xi_coordenadas


@app.cell(hide_code=True)
def _(
    elemento_coordenadas,
    h3,
    mo,
    nos,
    np,
    phi_i,
    plt,
    slide,
    x,
    xi_coordenadas,
):
    _e = elemento_coordenadas.value
    _xi = xi_coordenadas.value
    _xa, _xb = nos[_e], nos[_e + 1]
    _comprimento = _xb - _xa
    _X = _xi * _comprimento
    _ponto = _xa + _X
    _xi_grafico = np.linspace(0, 1, 101)
    _fig, (_ax_global, _ax_local) = plt.subplots(1, 2, figsize=(10, 3))
    _colors = ['navy', 'orangered']
    for _local, _global in enumerate((elemento_coordenadas.value, elemento_coordenadas.value + 1)):
        _ax_global.plot(x, phi_i(_global, x, nos), color=f'{_colors[_local]}',
                        label=fr'$\phi_{_global}$', lw=2)
        _ax_global.plot(_ponto, phi_i(_global, np.array([_ponto]), nos)[0],
                        'o', color=f'{_colors[_local]}', ms=8)
    _ax_global.axvspan(_xa, _xb, color='gray', alpha=0.15)
    _ax_global.set(xlabel='$x$', ylabel='Função de forma', title='Global')
    _ax_local.plot(_xi_grafico, 1 - _xi_grafico, color='C0',
                   label=r'$\widetilde{\phi}_0$', lw=2)
    _ax_local.plot(_xi_grafico, _xi_grafico, color='C1',
                   label=r'$\widetilde{\phi}_1$', lw=2)
    _ax_local.scatter([xi_coordenadas.value, xi_coordenadas.value], [1 - xi_coordenadas.value, xi_coordenadas.value], color=_colors, s=60, zorder=10)
    _ax_local.set(xlabel=r'$\xi$', title='Local')
    for _ax in (_ax_global, _ax_local):
        _ax.axvline(_ponto if _ax is _ax_global else _xi, color='gray', ls=':', zorder=-1)
        _ax.grid(ls=':')
        _ax.legend()
    _fig.tight_layout()
    mo.vstack([
        slide(h3), mo.md(r"""
        Vamos explorar esses dois sistemas de coordenadas:
        """),
        mo.center(mo.mpl.interactive(_fig)),
        mo.center(mo.hstack([mo.vstack([mo.md(rf"$x_a={_xa:.2f}$"), mo.md(rf"$x_b={_xb:.2f}$"), mo.md(rf"$x={_ponto:.2f}$")]), mo.vstack([mo.md(rf"$X=x-x_a={_X:.2f}$"), mo.md(rf"$\xi=X/L_e={_xi:.2f}$"), mo.md(rf"$\widetilde{{\phi}}_0={1 - _xi:.2f}$ e "
            rf"$\widetilde{{\phi}}_1={_xi:.2f}$.")])], gap=2, widths=[1, 1]).style(width="600px")),
        mo.center(mo.vstack([elemento_coordenadas, xi_coordenadas])),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 2. Derivando o método dos elementos finitos a partir da perspectiva da mecânica dos sólidos
    """)


@app.cell
def _(DEV, mo, secao, slide):
    h4 = secao("2.1", "Equilíbrio em um elemento", "", *DEV)

    mo.vstack([slide(h4), mo.md(r"""
    Na seção anterior vimos que uma função pode ser aproximada por uma combinação linear de funções de forma.
    """)])
    return (h4,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Agora vamos usar essa ideia em um problema da mecânica dos sólidos: **uma barra submetida a uma força axial**.
    """)


@app.cell
def _(mo):
    mo.md(r"""
    O plano é:

    1. Relembrar o que já sabemos sobre **barras sob cargas axiais** (_tensão, deformação e lei de Hooke..._)
    """)


@app.cell
def _(mo):
    mo.md(r"""
    2. Ver que **um elemento finito se comporta de maneira análoga**: como uma barra elástica (como uma mola)
    """)


@app.cell
def _(mo):
    mo.md(r"""
    3. Obter a **matriz de rigidez do elemento**
    """)


@app.cell
def _(mo):
    mo.md(r"""
    4. **Agregar** os elementos de uma malha na matriz de rigidez global (_assembly_)
    """)


@app.cell
def _(h4, mo, mpl, plt, slide):
    # Barra tracionada: configuração inicial, seção transversal A
    _l0, _h0 = 6.0, 0.85
    _ew = 0.6

    _fig, _ax = plt.subplots(figsize=(6.2, 3), dpi=150)

    # engaste
    _ax.plot([0, 0], [-1.6, 1.6], color="k", lw=2.5)
    for _y in [-1.5, -0.9, -0.3, 0.3, 0.9, 1.5]:
        _ax.plot([0, -0.35], [_y, _y - 0.35], color="k", lw=1.5)

    # eixos
    _ax.annotate("", xy=(0, 2.4), xytext=(0, 1.2), arrowprops=dict(arrowstyle="-|>", color="0.45", lw=1))
    _ax.text(0.12, 2.25, "$y$", fontsize=14)
    _ax.annotate("", xy=(1.6, 0.0), xytext=(0.3, 0.0), arrowprops=dict(arrowstyle="-|>", color="0.45", lw=1))
    _ax.text(0.75, 0.12, "$x$", fontsize=14)

    # barra e seção A
    _ax.plot([0, _l0], [_h0, _h0], color="0.35", lw=1.2)
    _ax.plot([0, _l0], [-_h0, -_h0], color="0.35", lw=1.2)
    _ax.add_patch(mpl.patches.Ellipse((_l0, 0), _ew, 2 * _h0, fc="#1fa2e0", ec="#123a8a", lw=1.5, zorder=3))
    _ax.plot([_l0 + 0.1, _l0 + 0.75], [0.7, 1.75], color="#5ab0e6", lw=1)
    _ax.text(_l0 + 0.85, 1.9, r"$\mathbf{A}$", color="#1d3a7a", fontsize=18)

    # carga
    _ax.annotate("", xy=(_l0 + 2.4, 0), xytext=(_l0, 0),
                 arrowprops=dict(arrowstyle="-|>", color="#f25c5c", lw=2, mutation_scale=18), zorder=4)
    _ax.text(_l0 + 0.95, 0.35, r"$\mathbf{P_x}$", color="#e02020", fontsize=18)

    # cota l0
    for _x in (0, _l0):
        _ax.plot([_x, _x], [-_h0 - 0.1, -1.6], color="0.6", lw=0.6)
    _ax.annotate("", xy=(0, -1.45), xytext=(_l0, -1.45), arrowprops=dict(arrowstyle="<|-|>", color="0.4", lw=1))
    _ax.text(_l0 / 2, -1.15, "$l_0$", ha="center", va="center", fontsize=20)

    _ax.set_xlim(-0.6, _l0 + 2.6)
    _ax.set_ylim(-1.9, 2.6)
    _ax.set_aspect("equal")
    _ax.axis("off")
    _fig.tight_layout()


    mo.vstack([slide(h4), mo.md(r"""
    Considere uma barra de seção transversal $A$ e comprimento $L$, engastada em uma extremidade e puxada na outra por uma força axial $P_x$, como na figura abaixo:

    Assumiremos comportamento elástico linear, pequenas deformações, material homogêneo e propriedades $E$ e $A$ constantes ao longo da barra.
    """), mo.center(_fig), mo.md('Essa barra obedece às seguintes relações:'), mo.hstack([mo.md(r'''
    $$
    \sigma = \frac{P_x}{A} \qquad \text{(tensão normal média)} \tag{8}
    $$'''), mo.md(r'''$$
    \varepsilon = \frac{\Delta l}{l_0}  = \frac{\delta}{l_0} \qquad \text{(deformação linear)} \tag{9}
    $$
    ''')], widths="equal"), mo.md(r'''
    $$
    E = \frac{\sigma}{\varepsilon} \qquad \text{(módulo de elasticidade)} \tag{10}
    $$
    ''') ])


@app.cell
def _(h4, mo, mpl, plt, slide):
    # Barra tracionada: configuração deformada (l0 -> lf, Δl = δ)
    _l0, _dl, _h0, _hf = 6.0, 1.2, 0.85, 0.75   # comprimento, alongamento, meia-altura inicial/final
    _lf = _l0 + _dl
    _ew = 0.55                                  # largura (em x) das elipses da seção

    _fig, _ax = plt.subplots(figsize=(9, 2.5), dpi=150)

    # engaste
    _ax.plot([0, 0], [-1.6, 1.6], color="k", lw=2.5)
    for _y in [-1.5, -0.9, -0.3, 0.3, 0.9, 1.5]:
        _ax.plot([0, -0.35], [_y, _y - 0.35], color="k", lw=1.5)

    # eixos
    _ax.annotate("", xy=(0, 2.4), xytext=(0, 1.2), arrowprops=dict(arrowstyle="-|>", color="0.45", lw=1))
    _ax.text(0.12, 2.25, "$y$", fontsize=14)
    _ax.annotate("", xy=(1.6, 0.0), xytext=(0.3, 0.0), arrowprops=dict(arrowstyle="-|>", color="0.45", lw=1))
    _ax.text(0.75, 0.12, "$x$", fontsize=14)

    # geometria inicial (pontilhada) e deformada (contínua)
    _ax.plot([0, _l0], [_h0, _h0], ":", color="0.35", lw=1.2)
    _ax.plot([0, _l0], [-_h0, -_h0], ":", color="0.35", lw=1.2)
    _ax.add_patch(mpl.patches.Ellipse((_l0, 0), _ew, 2 * _h0, fill=False, ls=":", ec="0.35", lw=1.2))
    _ax.plot([0, _lf], [_hf, _hf], color="0.35", lw=1.2)
    _ax.plot([0, _lf], [-_hf, -_hf], color="0.35", lw=1.2)
    _ax.add_patch(mpl.patches.Ellipse((_lf, 0), _ew * 0.9, 2 * _hf, fc="#1fa2e0", ec="#123a8a", lw=1.5, zorder=3))

    # carga
    _ax.annotate("", xy=(_lf + 2.1, 0), xytext=(_lf + 0.05, 0),
                 arrowprops=dict(arrowstyle="-|>", color="#f25c5c", lw=2, mutation_scale=18))
    _ax.text(_lf + 0.6, 0.35, r"$\mathbf{P_x}$", color="#e02020", fontsize=18)

    # cotas
    def _cota(x0, x1, y, label, dy=0.28, fs=18):
        _ax.annotate("", xy=(x0, y), xytext=(x1, y), arrowprops=dict(arrowstyle="<|-|>", color="0.4", lw=1))
        _ax.text((x0 + x1) / 2, y + dy, label, ha="center", va="center", fontsize=fs)

    for _x in (0, _l0, _lf):
        _ax.plot([_x, _x], [-_h0 - 0.1, -2.6], color="0.6", lw=0.6)
    _cota(0, _l0, -1.35, "$l_0$")
    _cota(_l0, _lf, -1.35, r"$\Delta l$")
    _cota(0, _lf, -2.45, "$l_f$")
    _ax.text(_lf + 0.35, -1.85, r"$\Delta l\, =\, \delta$", fontsize=18)

    _ax.set_xlim(-0.6, _lf + 2.4)
    _ax.set_ylim(-2.9, 2.6)
    _ax.set_aspect("equal")
    _ax.axis("off")
    _fig.tight_layout()

    mo.vstack([slide(h4), mo.md(r"""Após a deformação temos:"""), mo.center(_fig)])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Considerando a lei de Hooke:

    $$
    \sigma = E \ \varepsilon \tag{11}
    $$
    """).style({"--eq-gap": "-1em"})


@app.cell
def _(mo):
    mo.md(r"""
    Substituindo as relações de tensão e deformação na lei de Hooke, para $l_0=L$, obtemos:

    $$
    \frac{P_x}{A} = E \ \frac{\delta}{L} \tag{12}
    $$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Logo, a força e o alongamento estão relacionados como em uma mola axial de rigidez $k=EA/L$:

    $$
    P_x=\frac{EA}{L}\delta \tag{13}
    $$
    """)


@app.cell
def _(h4, mo, slide):
    mo.vstack([slide(h4), mo.md(r"""**Um elemento finito se comporta de maneira análoga!**""")])


@app.cell
def _(mo, mpl, plt):
    # ---------- Figura 1: malha 1D com 3 elementos ----------
    _azul, _azul_esc = "#2f80ed", "#1d4ed8"
    _fig_malha, _ax = plt.subplots(figsize=(9, 1.5), dpi=150)
    _xs = [0, 3, 6, 9]
    _ax.plot([_xs[0], _xs[-1]], [0, 0], color=_azul, lw=2.5, zorder=1)
    _ax.scatter(_xs, [0] * 4, s=170, color=_azul, edgecolor="k", lw=1.5, zorder=3)
    for _i, _x in enumerate(_xs):
        _ax.text(_x + 0.15, -0.42, f"{_i + 1}", fontsize=12, fontweight="bold", ha="center")
    for _i in range(3):
        _ax.text((_xs[_i] + _xs[_i + 1]) / 2, 0.22, f"E{_i + 1}", color=_azul,
                 fontsize=12, fontweight="bold", ha="center")
    # engaste no nó 1
    _ax.plot([0, 0], [-0.55, 0.55], color="k", lw=2.5, zorder=2)
    for _y in [-0.5, -0.25, 0.0, 0.25, 0.5]:
        _ax.plot([0, -0.2], [_y, _y - 0.15], color="k", lw=1.3)
    # força externa
    _ax.add_patch(mpl.patches.FancyArrow(_xs[-1] + 0.35, 0, 1.6, 0, width=0.32,
                  head_width=0.75, head_length=0.6, length_includes_head=True,
                  color=_azul, ec=_azul_esc, zorder=2))
    _ax.text(_xs[-1] + 2.15, -0.12, r"$F_{ext}$", fontsize=15)
    _ax.set_xlim(-0.6, 12.2)
    _ax.set_ylim(-0.7, 0.6)
    _ax.set_aspect("equal")
    _ax.axis("off")
    _fig_malha.tight_layout()
    plt.close(_fig_malha)



    mo.vstack([
        mo.md("**Considere a malha abaixo:**"),
        mo.center(_fig_malha),
    ])


@app.cell
def _(mo, mpl, plt):
    _azul, _azul_esc = "#2f80ed", "#1d4ed8"


    # ---------- Figura 2: elemento E2 isolado ----------
    _fig_e2, _ax = plt.subplots(figsize=(3.6, 1.2), dpi=150)
    _ax.plot([0, 3], [0, 0], color=_azul, lw=2.5, zorder=1)
    _ax.scatter([0, 3], [0, 0], s=150, color=_azul, edgecolor="k", lw=1.5, zorder=3)
    for _x0, _dx in [(-0.3, -0.9), (3.3, 0.9)]:
        _ax.add_patch(mpl.patches.FancyArrow(_x0, 0, _dx, 0, width=0.16, head_width=0.38,
                      head_length=0.3, length_includes_head=True, color=_azul,
                      ec=_azul_esc, zorder=2))
    _ax.text(0, -0.42, "2", fontsize=11, fontweight="bold", ha="center")
    _ax.text(3, -0.42, "3", fontsize=11, fontweight="bold", ha="center")
    _ax.text(1.5, -0.42, r"$L_e$", fontsize=14, ha="center")
    _ax.text(-0.85, -0.62, r"$P_2$", fontsize=14, ha="center")
    _ax.text(3.85, -0.62, r"$P_3$", fontsize=14, ha="center")
    _ax.set_xlim(-1.4, 4.4)
    _ax.set_ylim(-0.8, 0.35)
    _ax.set_aspect("equal")
    _ax.axis("off")
    _fig_e2.tight_layout()
    plt.close(_fig_e2)

    mo.vstack([
        mo.hstack([mo.md("**Vamos analisar o equilíbrio mecânico no 2° elemento (E2):**"), mo.center(_fig_e2)]),
    ])


@app.cell
def _(mo):
    _c = "#2f80ed"  # destaque em azul (texto e LaTeX)

    _esquerda = mo.vstack([
        mo.md(rf"""
    **Dentro desse elemento, o deslocamento axial (que chamávamos de <span style="color:{_c}">$\delta$</span>, e agora chamamos de <span style="color:{_c}">$u$</span>) é aproximado usando as funções de forma:**

    $$
    u(X) \cong u_h(X) = u_2\,\tilde{{\varphi}}_0(X) + u_3\,\tilde{{\varphi}}_1(X) \tag{{14}}
    $$
    """).style({"--eq-gap": "-1em"}),
        ])

    _direita = mo.vstack([
        mo.md(r"""
    **onde:**

    $$
    \tilde{\varphi}_0(X) = 1 - \frac{X}{L_e} \tag{{15}}
    $$

    $$
    \tilde{\varphi}_1(X) = \frac{X}{L_e} \tag{{16}}
    $$
    """).style({"--eq-gap": "-0.4em"}),
    ])

    mo.vstack([
        mo.hstack([_esquerda, _direita], widths=[1.15, 1], gap=2, align="start"),
    ])


@app.cell
def _(mo):
    _c = "#2f80ed"  # destaque em azul (texto e LaTeX)

    _esquerda = mo.vstack([
        mo.hstack([mo.md(rf"""
    <span style="color:{_c}">**Substituindo:**</span>

    $$
    \color{{{_c}}} u_h(X) = u_2\left(1 - \frac{{X}}{{L_e}}\right) + u_3\left(\frac{{X}}{{L_e}}\right) \tag{{17}}
    $$
    """).style({"--eq-gap": "-1em"}),
        ], widths=[1, 2], align="center"),
    ])

    _direita = mo.vstack([
        mo.md(rf"""
    <span style="color:{_c}">**Logo:**</span>

    $$
    u_h(X) = u_2 + \frac{{u_3 - u_2}}{{L_e}}\,X \tag{{18}}
    $$
    """).style({"--eq-gap": "-1em"}),
    ])

    mo.vstack([
        mo.hstack([_esquerda, _direita], widths=[1.15, 1], gap=2, align="start"),
    ])


@app.cell
def _(h4, mo, slide):
    mo.vstack([slide(h4), mo.md(r"""Assim, o deslocamento no 2° elemento é dado por: 
    $$
    u_h(X) = u_2 + \frac{{u_3 - u_2}}{{L_e}}\,X \tag{{18}}
    $$""")])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Lembramos que a deformação, $\epsilon$ é dada por:

    $$
    \epsilon = \frac{{du_h}}{{dX}} \tag{{19}}
    $$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Logo:

    $$\quad \epsilon = \frac{{u_3 - u_2}}{{L_e}} \tag{20}$$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Pela lei de Hooke, temos: $\sigma = E\,\epsilon$

    Substituindo...

    $$
    \sigma = E\left(\frac{u_3 - u_2}{L_e}\right) \tag{21}
    $$
    """)


@app.cell
def _(h4, mo, slide):
    mo.vstack([slide(h4), mo.md(r"""
    Temos também que a tensão no elemento é dada pela força axial normal $N$, logo:

    $$
    \frac{N}{A} = E\left(\frac{u_3 - u_2}{L_e}\right) \tag{{22}}
    $$""").style({"--eq-gap": "-0.5em"})])


@app.cell
def _(mo):
    mo.md(r"""
    E, assim:
    $$
    N = AE\left(\frac{u_3 - u_2}{L_e}\right) \tag{23}
    $$
    """).style({"--eq-gap": "-1em"})


@app.cell(hide_code=True)
def _(mo, mpl, plt):
    # ---------- Figura: elemento E2 em equilíbrio ----------
    _azul, _azul_esc = "#2f80ed", "#1d4ed8"
    _fig_e2, _ax = plt.subplots(figsize=(3.6, 1.2), dpi=150)
    _ax.plot([0, 3], [0, 0], color=_azul, lw=2.5, zorder=1)
    _ax.scatter([0, 3], [0, 0], s=150, color=_azul, edgecolor="k", lw=1.5, zorder=3)
    for _x0, _dx in [(-0.3, -0.9), (3.3, 0.9)]:
        _ax.add_patch(mpl.patches.FancyArrow(_x0, 0, _dx, 0, width=0.16, head_width=0.38,
                      head_length=0.3, length_includes_head=True, color=_azul,
                      ec=_azul_esc, zorder=2))
    _ax.text(0, -0.42, "2", fontsize=11, fontweight="bold", ha="center")
    _ax.text(3, -0.42, "3", fontsize=11, fontweight="bold", ha="center")
    _ax.text(1.5, -0.42, r"$L$", fontsize=14, ha="center")
    _ax.text(-0.85, -0.62, r"$P_2$", fontsize=14, ha="center")
    _ax.text(3.85, -0.62, r"$P_3$", fontsize=14, ha="center")
    _ax.set_xlim(-1.4, 4.4)
    _ax.set_ylim(-0.8, 0.35)
    _ax.set_aspect("equal")
    _ax.axis("off")
    _fig_e2.tight_layout()
    plt.close(_fig_e2)

    mo.vstack([mo.md(r"""
    Lembremos que o elemento está em equilíbrio!
    """), mo.center(_fig_e2), mo.md('Logo, temos $P_2 = -N$ e $P_3 = N$')])


@app.cell
def _(mo):
    mo.vstack([mo.md(r"""
    Assim, podemos reorganizar:
    """).style({'margin-bottom': "-1.5em"}), mo.hstack([mo.md(r'''$$
    \textsf{No nó 2:}\quad P_2 = -\frac{AE}{L_e}\,(u_3 - u_2) \tag{{24}}
    $$
    '''), mo.md(r'''$$
    \textsf{No nó 3:}\quad P_3 = \frac{AE}{L_e}\,(u_3 - u_2) \tag{{25}}
    $$''')], widths='equal')])


@app.cell(hide_code=True)
def _(h4, mo, slide):
    # ---------- Conteúdo ----------
    _c = "#2f80ed"  # destaque em azul
    _gap = {"--eq-gap": "-1em"}

    mo.vstack([slide(h4), mo.md(r"""
    O que nos dá um sistema com duas equações e duas incógnitas!
    $$
    \begin{cases}
    P_2 = -\dfrac{AE}{L_e}\,(u_3 - u_2) \\[2ex]
    P_3 = \dfrac{AE}{L_e}\,(u_3 - u_2)
    \end{cases}
    \qquad \Longrightarrow \qquad
    \frac{AE}{L_e}
    \begin{bmatrix} 1 & -1 \\ -1 & 1 \end{bmatrix}
    \begin{bmatrix} u_2 \\ u_3 \end{bmatrix}
    =
    \begin{bmatrix} P_2 \\ P_3 \end{bmatrix} \tag{26}
    $$
    """).style(_gap).style({"margin-bottom": "-2em"}),
    mo.md(rf"""
    ⚠️ **O que acontece se <span style="color:{_c}">$u_3 = u_2$</span>?**
    """),
    ])


@app.cell(hide_code=True)
def _(mo):
    deslocamento_local_0 = mo.ui.slider(
        start=-5, stop=5, step=0.1, value=1, show_value=True, label="u₀ (mm)", debounce=True
    )
    deslocamento_local_1 = mo.ui.slider(
        start=-5, stop=5, step=0.1, value=1, show_value=True, label="u₁ (mm)", debounce=True
    )
    return deslocamento_local_0, deslocamento_local_1


@app.cell(hide_code=True)
def _(deslocamento_local_0, deslocamento_local_1, mo, np, plt):
    _u0 = deslocamento_local_0.value
    _u1 = deslocamento_local_1.value
    _comprimento = 1.0
    _modulo = 200e9
    _epsilon = (_u1 - _u0) / 1000 / _comprimento
    _sigma = _modulo * _epsilon / 1e6
    _pontos = np.array([0, _comprimento])
    _u = np.array([_u0, _u1])
    _fig, (_ax_barra, _ax_u) = plt.subplots(2, 1, figsize=(8, 3.25))
    _ax_barra.plot(_pontos, [0.25, 0.25], 'o-', color='gray', lw=4, label='Original')
    _ax_barra.plot(_pontos + 20 * _u / 1000, [0.15, 0.15], 'o-',
                   color='orangered', lw=4, label='Deformada (20×)')
    _ax_barra.set(xlabel='$x$ (m)', yticks=[], ylim=[-0.25, 0.3], title='Elemento axial')
    _ax_barra.legend(loc='lower left', fontsize=8)
    _ax_barra.grid(ls=':')
    _ax_u.plot(_pontos, _u, 'o-', color='C0')
    _ax_u.set(xlabel='$x$ (m)', ylabel='$u$ (mm)', title='Deslocamento interpolado')
    _ax_u.grid(ls=':')
    _fig.tight_layout()
    _movimento = ("**Movimento de corpo rígido:** não há deformação nem tensão."
                  if np.isclose(_u0, _u1, rtol=0, atol=1e-9) else "")
    mo.vstack([
        mo.md("Ajuste os deslocamentos dos dois nós de um elemento de 1 m."),
        mo.md("Adotamos $E=200$ GPa e elasticidade linear; a barra deformada "
              "é ampliada 20 vezes para facilitar a visualização."),
        mo.hstack([mo.mpl.interactive(_fig),
        mo.vstack([deslocamento_local_0,
        deslocamento_local_1,
        mo.md(rf"$\varepsilon=(u_1-u_0)/L_e={_epsilon:.5f}$; "),
        mo.md(rf"$\sigma=E\varepsilon={_sigma:.1f}$ MPa."),
        mo.md(_movimento)
        ])])

    ])


@app.cell
def _(h4, mo, slide):
    mo.vstack([slide(h4), mo.md(r"""
    Voltando ao sistema de equações lineares dos deslocamentos do elemento finito, temos:
    """).style({"--eq-gap": "-0.5em"})])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    $$
    \mathbf{K}^{(e)}\mathbf{u}^{(e)}=\mathbf{f}_{\mathrm{nodais}}^{(e)}, \tag{27}
    $$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Onde $\mathbf{K}$ é a matriz de rigidez do elemento $e$:

    $$
    \mathbf{K}^{(e)}=\frac{EA}{L_e}
    \begin{bmatrix}1&-1\\-1&1\end{bmatrix} \tag{28}
    $$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Observe que a matriz de rigidez do elemento é singular!
    """)


@app.cell
def _(mo):
    mo.md(r"""
    Isso ocorre porque um deslocamento rígido igual nos dois nós não produz deformação nem força interna, e, portanto, não é possível encontrar uma solução única **sem impor condições de contorno**!
    """)


@app.cell(hide_code=True)
def _(DEV, mo, secao, slide):
    h5 = secao("2.2", "Montagem da matriz de rigidez global", "", *DEV)


    mo.vstack([slide(h5), mo.md(r"""
    Num problema de FEM, estamos buscando encontrar os <mark>valores nodais do deslocamento $u_i$</mark> que satisfazem a equação global de equilíbrio, de forma que possamos encontrar $u_h(x)$ em qualquer ponto do domínio.
    """).style({"--eq-gap": "-0.5em"})])
    return (h5,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Assim, precisamos combinar as contribuições de cada elemento na matriz global, considerando a posição de seus nós globais, e as propriedades físicas e geométricas de cada elemento.
    """)


@app.cell(hide_code=True)
def _(mo, plt):
    _fig = plt.figure(figsize=(8, 2))

    plt.plot([0, 1, 2], [0, 0, 0], '-o', color='k', lw=4, zorder=-1)

    # Label dos elementos
    for _e in range(2):
        plt.text((_e + 0.5), 0.01, f"Elemento {_e}", ha='center', color='k')

    # Label dos nós
    for _i in range(3):
        plt.text(_i, -0.02, f"Nó {_i}", ha='center', color='orangered')

    plt.yticks([])

    mo.vstack([mo.md(r"""Considere a malha de dois elementos abaixo:

    """), mo.hstack([_fig, mo.md(r"""$$
    \mathbf{K}^{(0)}=\begin{bmatrix}k_0&-k_0\\-k_0&k_0\end{bmatrix} \tag{29}
    $$
    """), mo.md(r"""$$
    \mathbf{K}^{(1)}=\begin{bmatrix}k_1&-k_1\\-k_1&k_1\end{bmatrix} \tag{30}
    $$
    """)], widths=[1.3, 1, 1], justify="start")])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Na montagem, somamos cada contribuição local nas posições dos seus nós globais. Por exemplo, para a malha acima, com rigidez $K_e=EA/L_e$, a matriz de rigidez global é dada por:

    $$
    \mathbf{K}=
    \begin{bmatrix}
    k_0&-k_0&0\\
    -k_0&k_0+k_1&-k_1\\
    0&-k_1&k_1
    \end{bmatrix} \tag{31}
    $$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    No nó global 1 (2ª linha e 2ª coluna, com indexação iniciada em zero), somam-se as contribuições dos elementos $E_0$ e $E_1$, resultando no termo diagonal $k_0+k_1$.
    """)


@app.cell(hide_code=True)
def _(h5, mo, slide):
    mo.vstack([slide(h5), mo.md(r"""
    Para o caso com uma carga distribuída axial $q(x)$, esta também é convertida em forças nodais equivalentes, integrando as funções de forma. Para $q$ constante isso resulta em:

    $$
    \mathbf{f}_q^{(e)}=\int_0^{L_e}
    \begin{bmatrix}\widetilde{\phi}_0\\\widetilde{\phi}_1\end{bmatrix}q\,dX
    =\frac{qL_e}{2}\begin{bmatrix}1\\1\end{bmatrix} \tag{32}
    $$
    """).style({"--eq-gap": "-0.5em"})])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A montagem resulta no sistema linear global:

    $$
    \mathbf{K}\mathbf{u}=\mathbf{F} \tag{33}
    $$
    """)


@app.cell(hide_code=True)
def _(mo):
    n_assembly = mo.ui.slider(
        start=1,
        stop=5,
        step=1,
        value=1,
        show_value=True,
        label="Número de elementos",
        debounce=True
    )
    return (n_assembly,)


@app.cell
def _(A, E, L, h5, mo, n_assembly, np, plt, slide):
    _cores = ['navy', 'dodgerblue', 'orangered', 'coral', 'goldenrod']

    def _cor(_e):
        return _cores[_e % len(_cores)]

    _n = n_assembly.value
    _nos = np.linspace(0, L, _n + 1)
    _rigidez_elemento = E * A / (L / _n)
    _local = _rigidez_elemento * np.array([[1, -1], [-1, 1]])
    _global = np.zeros((_n + 1, _n + 1))
    _termos = [[[] for _ in range(_n + 1)] for _ in range(_n + 1)]

    for _e in range(_n):
        for _i in range(2):
            for _j in range(2):
                _global[_e + _i, _e + _j] += _local[_i, _j]
                _termos[_e + _i][_e + _j].append(
                    rf"\textcolor{{{_cor(_e)}}}{{k_{{{_i}{_j}}}^{{({_e})}}}}"
                )

    _simbolica = r" \\ ".join(
        " & ".join(" + ".join(_entrada) if _entrada else "0" for _entrada in _linha)
        for _linha in _termos
    )
    _numerica = r" \\ ".join(
        " & ".join(f"{_valor / 1e8:.4f}" for _valor in _linha)
        for _linha in _global
    )
    _deslocamentos = r" \\ ".join(rf"u_{{{_i}}}" for _i in range(_n + 1))
    _forcas = r" \\ ".join(rf"F_{{{_i}}}" for _i in range(_n + 1))

    _fig, _ax = plt.subplots(figsize=(8, 1.4))
    for _e in range(_n):
        _ax.plot(_nos[_e:_e + 2], [0, 0], color=_cor(_e), lw=3)
        _ax.text((_nos[_e] + _nos[_e + 1]) / 2, 0.04, 'Elemento ' + str(_e),
                 ha='center', color=_cor(_e))
    _ax.plot(_nos, np.zeros_like(_nos), 'o', color='black', ms=8, zorder=10)
    for _i, _no in enumerate(_nos):
        _ax.text(_no, -0.1, 'Nó ' + str(_i), ha='center', color='black')
    _ax.set(xlabel='$x$ (m)', yticks=[], ylim=(-0.15, 0.15))
    _ax.grid(ls=':')
    _fig.tight_layout()

    mo.vstack([slide(h5),
        mo.md(r"""
        Vamos visualizar a montagem dos elementos para uma malha unidimensional. Escolha o número de elementos da malha abaixo que representa uma barra uniforme:
        """),
        mo.center(n_assembly),
        mo.center(mo.mpl.interactive(_fig)),
        mo.md(
            r"Cada componente $k_{ij}^{(e)}$ vem da linha local $i$ e coluna local "
            r"$j$ da matriz do elemento $e$. Na montagem, contribuições que chegam "
            r"à mesma posição global são somadas explicitamente:"
            + "\n\n"
            + r"$$\mathbf{K}\mathbf{u} = \mathbf{F}: \quad \begin{bmatrix}"
            + _simbolica + r"\end{bmatrix}\begin{bmatrix}"
            + _deslocamentos + r"\end{bmatrix} = \begin{bmatrix}"
            + _forcas + r"\end{bmatrix}$$"
        ).style({"--eq-gap": "-0.5em"}),
    ])


@app.cell(hide_code=True)
def _(DEV, mo, secao, slide):
    h6 = secao("2.3", "Condições de contorno", "", *DEV)


    mo.vstack([slide(h6), mo.md(r"""

    Para poder determinar uma solução única para o campo de deslocamentos é necessário impor **condições de contorno**. 
    """).style({"--eq-gap": "-0.5em"})])
    return (h6,)


@app.cell
def _(mo):
    mo.md(r"""
    Para uma barra livre, não há restrição de deslocamento, e a solução não é única: qualquer translação rígida da barra satisfaz a equação de equilíbrio.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    No caso de uma barra engastada, o deslocamento do nó do engaste é conhecido e igual a zero, $u_0=0$, e isso reduz o sistema de equações global:

    $$
    \begin{bmatrix}
    k_0&-k_0&0\\
    -k_0&k_0+k_1&-k_1\\
    0&-k_1&k_1
    \end{bmatrix}
    \begin{bmatrix}
    0
    \\
    u_1
    \\
    u_2
    \end{bmatrix}=
    \begin{bmatrix}
    F_0
    \\
    F_1
    \\
    F_2
    \end{bmatrix}
    \tag{34}
    $$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Logo:

    $$
    \begin{bmatrix}
    k_0+k_1&-k_1\\
    -k_1&k_1
    \end{bmatrix}
    \begin{bmatrix}
    u_1
    \\
    u_2
    \end{bmatrix}=
    \begin{bmatrix}
    F_1
    \\
    F_2
    \end{bmatrix}
    \tag{35}
    $$
    """)


@app.cell
def _(h6, mo, slide):
    mo.vstack([slide(h6), mo.md(r"""
    Vamos explorar as diferentes condições de contorno para uma barra unidimensional:
    """).style({"--eq-gap": "-0.5em"})])


@app.cell(hide_code=True)
def _(mo):
    condicao_barra = mo.ui.dropdown(
        options=["Livre", "Engastada", "Deslocamento imposto"],
        value="Livre",
        label="Condição de contorno",
    )
    return (condicao_barra,)


@app.cell(hide_code=True)
def _(condicao_barra, mo, np, plt):
    _K = 10.0 * np.array([[1, -1, 0], [-1, 2, -1], [0, -1, 1]])
    _F = np.array([0.0, 0.0, 10.0])

    def _latex_matriz(_valores):
        _matriz = np.atleast_2d(_valores)
        return (r"\begin{bmatrix}" + r" \\ ".join(
            " & ".join(f"{_v:.2f}" for _v in _linha) for _linha in _matriz
        ) + r"\end{bmatrix}")

    def _latex_vetor(_indices, _simbolo="u"):
        return (r"\begin{bmatrix}" + r" \\ ".join(
            rf"{_simbolo}_{{{_i}}}" for _i in _indices
        ) + r"\end{bmatrix}")

    _introducao = mo.md(
        "Barra ilustrativa com dois elementos, $k_e=10$ N/m e força aplicada "
        "$F_2=10$ N."
        + "\n\n"
        + r"$$\mathbf K=" + _latex_matriz(_K)
        + r"\ \mathrm{N/m},\qquad \mathbf F_{\mathrm{aplicada}}="
        + _latex_matriz(_F[:, None]) + r"\ \mathrm{N}$$"
    )
    if condicao_barra.value == "Livre":
        _resultado = mo.md(
            r"**Barra livre:** nenhum deslocamento foi prescrito, então nada impede que a barra inteira se desloque como corpo rígido. Um deslocamento uniforme $u_0 = u_1 = u_2$ não deforma nenhum elemento e, por isso, não gera força: $\mathbf{K}[1,\,1,\,1]^T = \mathbf{0}$. A matriz $\mathbf{K}$ é, portanto, singular e não pode ser invertida. Aqui $\sum F_i = 10$ N $\neq 0$: logo a barra não ficaria em repouso, ela aceleraria. Esse problema não tem solução estática."
        )
        _conteudo = mo.vstack([_introducao, condicao_barra, _resultado])
    else:
        _restritos = np.array([0, 2] if condicao_barra.value == "Deslocamento imposto"
                              else [0])
        _livres = np.array([i for i in range(3) if i not in _restritos])
        _u = np.zeros(3)
        if condicao_barra.value == "Deslocamento imposto":
            _u[0] = 1.0
            _u[2] = 2.0
        _K_ll = _K[np.ix_(_livres, _livres)]
        _lado_direito = _F[_livres] - _K[np.ix_(_livres, _restritos)] @ _u[_restritos]
        _u[_livres] = np.linalg.solve(_K_ll, _lado_direito)
        _reacoes = _K @ _u - _F
        _prescritos = ", ".join(rf"$u_{_i}={_u[_i]:.2f}$ m" for _i in _restritos)
        _nomes = [rf"$u_{{{_i}}}$" for _i in _livres]
        _indices = (", ".join(_nomes[:-1]) + " e " + _nomes[-1]
                if len(_nomes) > 1 else _nomes[0])
        _fig, _ax = plt.subplots(figsize=(7, 2.8))
        _ax.plot([0, 1, 2], _u, 'o-', color='C0', label='Deslocamento')
        _ax.plot(_restritos, _u[_restritos], 's', color='orangered', ms=8,
                 label='Deslocamento prescrito')
        _ax.set(xlabel='Nó', ylabel='$u$ (m)', xticks=[0, 1, 2])
        _ax.grid(ls=':')
        _ax.legend()
        _fig.tight_layout()
        _sistema = mo.md(
            r"$$" + _latex_matriz(_K_ll) + _latex_vetor(_livres)
            + "=" + _latex_matriz(_lado_direito[:, None]) + r"$$"
        )
        _respostas = mo.md(
            r"$$" + r",\qquad ".join(
                rf"u_{{{_i}}} = {_u[_i]:.2f}\ \mathrm{{m}}" for _i in _livres
            ) + r"$$"
        )
        _resultado = mo.md(
            fr"Deslocamentos prescritos: {_prescritos}. Graus de liberdade livres: {_indices}. ")
        _conteudo = mo.vstack([_introducao, condicao_barra, _resultado, mo.hstack([mo.mpl.interactive(_fig), mo.vstack([_sistema, _respostas], align="center")], widths='equal')])
    _conteudo


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 3. Exemplos numéricos
    """)


@app.cell
def _(PERS, mo, secao, slide):
    h7 = secao("3.1", "Exemplo 1: cabo de aço sob força concentrada na extremidade", "󱦹", *PERS)


    mo.vstack([slide(h7), mo.md(r"""

    Consideramos um cabo de seção constante, com comportamento linear elástico, engastado em $x=0$, com $x$ positivo para baixo. 

    Vamos desprezar o peso do cabo neste primeiro caso e considerar apenas a ação da força $P$ atuando na sua extremidade livre: 
    """).style({"--eq-gap": "-0.5em"})])
    return (h7,)


@app.cell
def _(np):
    # Funções para visualização da malha e elementos
    def plot_mesh(m, ax, c_nodes="dodgerblue", c_elements="goldenrod"):
        x = m.p[0]
        ax.plot(np.zeros_like(x), x, "o-", c=c_elements, lw=3, ms=8,
                markerfacecolor=c_nodes, markeredgecolor='k')
        for i, xi in enumerate(x):  # numeração dos nós
            if i == 0:
                ax.annotate(f"{i}", (0, xi), xytext=(7, 7),
                            textcoords="offset points", va="center", color=c_nodes)
            else:
                ax.annotate(f"{i}", (0, xi), xytext=(7, 0),
                            textcoords="offset points", va="center", color=c_nodes)
        for e in range(len(x) - 1):  # numeração dos elementos
            ax.annotate(f"E{e}", (0, 0.5*(x[e] + x[e+1])), xytext=(-10, 0),
                        textcoords="offset points", ha="right", va="center",
                        color=c_elements)

    return (plot_mesh,)


@app.cell
def _(L, MeshLine, mo, n_el, np, plot_mesh, plt):
    _fig, _ax = plt.subplots(figsize=(3, 6))
    m = MeshLine(np.linspace(0, L, n_el + 1))
    plot_mesh(m, _ax)

    _ax.axhline(0, color="k", lw=4, zorder=-1)                        # teto (engaste)
    _ax.annotate("", xy=(0, L + 0.25), xytext=(0, L),      # força P na ponta
                arrowprops=dict(arrowstyle="-|>", color="orangered", lw=2), zorder=-1)
    _ax.text(0.04, L + 0.2, "P", color="orangered")

    _ax.set_ylim(L + 0.4, -0.2)                            # y invertido: x cresce para baixo
    _ax.set_xlim(-0.3, 0.3)
    _ax.set_ylabel("x [m]"); _ax.set_xticks([])

    for s in ("top", "right", "bottom"):
        _ax.spines[s].set_visible(False)





    mo.hstack([mo.center(_fig), mo.md(r"""

    | Parâmetro | Símbolo | Valor |
    |---|:---:|---:|
    | Raio do cabo | $r$ | 20 mm |
    | Comprimento | $L$ | 2,0 m |
    | Área da seção | $A = \pi r^2 \quad$ | $1{,}257 \times 10^{-3}$ m² |
    | Módulo de Young | $E$ | 200 GPa |
    | Força na extremidade | $P$ | 10 kN |
    | Densidade | $\rho$ | 7850 kg/m³ |
    | Gravidade | $g$ | 9,81 m/s² |

    """)], widths=[1, 1])
    return (m,)


@app.cell(hide_code=True)
def _(h7, mo, slide):
    mo.vstack([slide(h7), mo.md(r"""

    A solução analítica é dada por:

    $$
    u(x)=\frac{Px}{EA}, \qquad N(x)=P, \qquad \sigma(x)=\frac{P}{A} \tag{36}
    $$
    """).style({"--eq-gap": "-0.5em"})])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    $$
    u(x)=\frac{10 \times 10^3 \, x}{200 \times 10^9 \, \pi(20 \times 10^{-3})^2} \tag{37}
    $$
    """)


@app.cell
def _(A, E, L, P, mo, n_el, np, plt):
    x_nos = np.linspace(0, L, n_el + 1)
    u_exato_ponta = P * x_nos / (E * A)
    _fig_2, _ax = plt.subplots(figsize=(4.5, 4.5))
    plt.plot(x_nos, u_exato_ponta * 1000, '-k', lw=2, label='Analítico')
    plt.xlabel('$x$ (m)')
    plt.ylabel('Deslocamento (mm)')
    plt.grid(ls=':')
    plt.legend()

    mo.center(_fig_2)
    return (x_nos,)


@app.cell(hide_code=True)
def _(h7, mo, slide):
    mo.vstack([slide(h7), mo.md(r"""

    Vamos encontrar a solução pelo método dos elementos finitos:
    """).style({"--eq-gap": "-0.5em"})])


@app.cell(hide_code=True)
def _(mo):
    mo.md("""
    **1. Definir os parâmetros**
    """)


@app.cell
def _(mo, np):
    # Dados em unidades SI
    r = 20 / 1000  # Raio do cabo (m)
    L = 2.0  # Comprimento (m)
    A = np.pi * r**2  # Área da seção (m²)
    E = 200e9  # Módulo de Young (Pa)
    P = 10e3  # Força concentrada na extremidade (N)
    rho, g = 7850, 9.81  # Densidade (kg/m³) e gravidade (m/s²)
    n_el = 4  # Número de elementos lineares

    mo.show_code()
    return A, E, L, P, g, n_el, rho


@app.cell
def _(mo):
    mo.md("""
    **2. Montar as matrizes locais**
    """)


@app.cell(hide_code=True)
def _(A, E, L, mo, n_el, np):
    # Comprimento de cada elemento (malha uniforme)
    L_e = L / n_el

    # Rigidez axial de um elemento de barra
    k_i = E * A / L_e

    # Matriz de rigidez local de cada elemento
    K_locais = []
    for _e in range(n_el):
        K_local = k_i * np.array([[ 1, -1],
                                  [-1,  1]])
        K_locais.append(K_local)

    mo.show_code()
    return K_locais, L_e


@app.cell
def _(h7, mo, slide):
    mo.vstack([slide(h7), mo.md(r"""
    **2. Montar as matrizes locais**
    """).style({"--eq-gap": "-0.5em"})])


@app.cell
def _(K_locais, mo):
    mo.matrix(K_locais[0], 'K^0', 'N/m')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **3. Montar a matriz global**
    """)


@app.cell
def _(K_locais, mo, np):
    n_nos = len(K_locais) + 1
    K = np.zeros((n_nos, n_nos))          # matriz global começa zerada

    for e, K_el in enumerate(K_locais):
        nos_e = [e, e + 1]                  # conectividade: nós globais do elemento e

        for i in range(2):                # linha local
            for j in range(2):            # coluna local
                K[nos_e[i], nos_e[j]] += K_el[i, j]

    mo.matrix(K, 'K', 'N/m')
    return K, n_nos


@app.cell
def _(h7, mo, slide):
    mo.vstack([slide(h7), mo.md(r"""
    **4. Resolver o sistema para encontrar os deslocamentos nodais**
    """).style({"--eq-gap": "-0.5em"})])


@app.cell
def _(K, P, mo, n_nos, np):
    # Vetor de forças: P aplicada no último nó
    F = np.zeros(n_nos)
    F[-1] = P

    # Condição de contorno: u_0 = 0 (engaste) → removemos a linha e a coluna 0
    K_red = K[1:, 1:]
    F_red = F[1:]

    # Resolver K_red · u_red = F_red  →  u_red = K_red⁻¹ · F_red
    u_h_red = np.linalg.inv(K_red) @ F_red

    # Vetor completo de deslocamentos (incluindo u_0 = 0)
    u_h = np.zeros(n_nos)
    u_h[1:] = u_h_red
    mo.vector(u_h, 'u_h', 'm')
    return (u_h,)


@app.cell
def _(A, E, L, P, h7, mo, n_nos, np, plt, slide, u_h):
    # --- Formatação (vírgula decimal) ---
    def _num(_v, _d=3):                                 # para LaTeX
        return "0" if _v == 0 else f"{_v:.{_d}f}".replace(".", "{,}")

    def _txt(_v, _d=4):                                 # para texto/tabela
        return f"{_v:.{_d}f}".replace(".", ",")

    def _sci(_v, _d=3):
        _exp = int(np.floor(np.log10(abs(_v))))
        return rf"{_num(_v / 10**_exp, _d)} \times 10^{{{_exp}}}"

    def _mat(_m, _d=3):
        _m = np.atleast_2d(_m)
        return (r"\begin{bmatrix}" + r" \\ ".join(
            " & ".join(_num(_v, _d) for _v in _l) for _l in _m
        ) + r"\end{bmatrix}")


    # Coordenadas dos nós e solução analítica u(x) = Px/EA
    _x_nos = np.linspace(0, L, n_nos)
    _x = np.linspace(0, L, 200)
    _u_analitica = P * _x / (E * A)
    _u_analitica_nos = P * _x_nos / (E * A)
    _erro = np.max(np.abs(u_h - _u_analitica_nos))

    # --- Texto da solução ---
    _tabela = "\n".join(
        f"| {_i} | {_txt(_x_nos[_i], 2)} | {_txt(u_h[_i] * 1e3, _d=14)} | {_txt(_u_analitica_nos[_i] * 1e3, _d=14)} |"
        for _i in range(n_nos))

    # Gráfico: x para baixo, como na figura do cabo
    _fig, _ax = plt.subplots(figsize=(5, 5))
    _ax.plot(_u_analitica * 1e3, _x, "k-", lw=2, label="Analítica")
    _ax.plot(u_h * 1e3, _x_nos, "--", color="goldenrod", ms=7, label="MEF")
    _ax.plot(_u_analitica_nos * 1e3, _x_nos, "o", color="dodgerblue", ms=7, label="Nós")
    _ax.set(xlabel="$u$ [mm]", ylabel="$x$ [m]", ylim=(L + 0.1, -0.1))
    _ax.grid(ls=":")
    _ax.legend(loc="lower left")
    _fig.tight_layout()

    mo.vstack([
        slide(h7),
        mo.md(r"""
    **5. Comparando as soluções**
    """).style({"--eq-gap": "-0.5em"}),
        mo.hstack([
            mo.center(_fig),
            mo.vstack([
                mo.md(r"A solução analítica avaliada nos nós é $u(x_i) = \dfrac{P x_i}{EA}$:"),
        mo.md(
            "| Nó | $x$ [m] | $u_h(x_i)$ [mm] | $u(x_i)$ [mm] |\n"
            "|:---:|---:|---:|---:|\n"
            + _tabela
        ),
                mo.md(
                    f"Maior diferença nos nós: {_erro:.1e} m, é só erro numérico! "
                ),
            ], gap=1),
        ], widths=[1, 1]),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Novamente, <mark>isso acontece pois estamos aproximando uma função linear com elementos lineares!</mark>
    """)


@app.cell(hide_code=True)
def _(PERS, mo, secao, slide):
    h8 = secao(
        "3.2", "Exemplo 2: cabo de aço sob ação do próprio peso", "󱦹", *PERS
    )

    mo.vstack(
        [
            slide(h8),
            mo.md(r"""

    Nós vamos manter os **mesmos dados** e a **mesma condição de contorno no deslocamento** (o engaste), mas vamos retirar a força concentrada na ponta. Nós vamos considerar **apenas a força do próprio peso do cabo!**
    """).style({"--eq-gap": "-0.5em"}),
        ]
    )
    return (h8,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    A carga distribuída uniforme é proporcional a densidade: $q=\rho Ag$, positiva e para baixo. O equilíbrio exige que a força normal de tração seja máxima no engaste e nula na ponta; **diminuindo** com $x$. A solução analítica é:

    """).style({"--eq-gap": "-1em"})


@app.cell
def _(A, Basis, ElementLineP1, LinearForm, asm, g, m, np, rho):
    basis = Basis(m, ElementLineP1())

    # Integra a carga distribuída contra cada função de forma global.
    q = rho * A * g  # Peso por unidade de comprimento (N/m)

    @LinearForm
    def peso(v, w):
        return q * v

    F_peso = asm(peso, basis)  # Forças nodais equivalentes, inclusive no engaste
    print('Forças nodais equivalentes (N):', np.round(F_peso, 2))
    print(f'Peso total: {F_peso.sum():.2f} N')
    return F_peso, peso, q


@app.cell
def _(A, F_peso, K, L, g, n_nos, np, rho):
    # Volume e massa do cabo
    V = A * L                # volume (m³)
    massa = rho * V          # massa (kg)

    # Peso total do cabo
    W = massa * g            # peso (N)

    # Força no engaste pelo MEF: R = K·u − F
    u_peso = np.zeros(n_nos)
    u_peso[1:] = np.linalg.solve(K[1:, 1:], F_peso[1:])
    R_peso = K @ u_peso - F_peso
    return V, W, massa, u_peso


@app.cell
def _(
    A,
    E,
    F_peso,
    K,
    L,
    L_e,
    V,
    W,
    m,
    massa,
    mo,
    n_nos,
    np,
    plot_mesh,
    plt,
    q,
    x_nos,
):
    # Solução por MEF e esforço normal em cada elemento: N = EA · du/dx
    _u_mef = np.zeros(n_nos)
    _u_mef[1:] = np.linalg.solve(K[1:, 1:], F_peso[1:])
    _N_mef = E * A * np.diff(_u_mef) / L_e
    _x_meio = (x_nos[:-1] + x_nos[1:]) / 2

    _fig, (ax_carga, ax_normal) = plt.subplots(1, 2, figsize=(7, 5), sharey=True)

    # --- Esquerda: malha + esforços internos ---
    plot_mesh(m, ax_carga)
    ax_carga.axhline(0, color='k', lw=4, zorder=-1)  # Teto

    # for _e in range(n_el):
    #     _xm = _x_meio[_e]
    #     # comprimento cresce com N (fora de escala, para as setas pequenas continuarem visíveis)
    #     _h = L_e * (0.12 + 0.33 * _N_mef[_e] / _N_mef.max())
    #     for _sinal in (-1, 1):  # par de setas opostas = tração
    #         ax_carga.annotate('', xy=(0.3, _xm + _sinal * _h), xytext=(0.3, _xm),
    #                           arrowprops=dict(arrowstyle='-|>', color='darkorange', lw=1.8))
    #     ax_carga.text(0.36, _xm, f'$N_{_e}$ = {_N_mef[_e]:.1f} N',
    #                   color='darkorange', fontsize=8, va='center')

    # Reação no engaste (para cima)
    ax_carga.annotate('', xy=(0, -0.17), xytext=(0, 0),
                      arrowprops=dict(arrowstyle='-|>', color='k', lw=1.8), zorder=-1)
    _reacao = (K @ _u_mef - F_peso)[0]
    ax_carga.text(0.04, -0.12, f'$R$ = {_reacao:.1f} N (para cima)', fontsize=8)

    ax_carga.set(xlim=(-0.3, 0.8), ylim=(L + 0.4, -0.25),
                 ylabel='$x$ (m)', title='Esforços internos (tração)')
    ax_carga.set_xticks([])

    # --- Direita: diagrama de N ---
    _x = np.linspace(0, L, 101)
    _N_exata = q * (L - _x)
    ax_normal.plot(_N_exata, _x, color='darkorange', label='Analítico')
    ax_normal.fill_betweenx(_x, 0, _N_exata, color='darkorange', alpha=0.2)
    # ax_normal.stairs(_N_mef, x_nos, orientation='horizontal', baseline=None,
    #                  color='goldenrod', lw=2.5, label='MEF')
    ax_normal.set(xlabel='$N$ (N)', title='Esforço normal')
    ax_normal.grid(ls=':')
    ax_normal.legend(loc='lower right', fontsize=8)

    _fig.tight_layout()

    # --- Coluna da direita: solução analítica + tabela ---
    def _br(_v, _d=2):
        return f"{_v:.{_d}f}".replace(".", ",")

    _analitica = mo.md(r"""
    **Solução analítica:**
    $$
    N(x) = q\,(L - x)  \tag{38}
    $$

    $$
    u(x) = \frac{q}{EA}\left(Lx - \frac{x^2}{2}\right) \tag{39}
    $$
    """).style({"--eq-gap": "-0.5em"})

    _tabela = mo.md(f"""
    | Grandeza | Valor |
    |---|---:|
    | Volume $V = AL$ | {_br(V * 1e3, 3)} L |
    | Massa $m = \\rho V$ | {_br(massa)} kg |
    | Peso $W = mg = qL$ | {_br(W)} N |
    """)

    mo.hstack([
        _fig,
        mo.vstack([_analitica, _tabela], gap=1, justify="end"),
    ], widths=[3.5, 2], align="center")


@app.cell
def _(h8, mo, slide):
    mo.vstack(
        [
            slide(h8),
            mo.md(r"""

    Claramente, agora o deslocamento não é mais linear:

    $$
    u(x) = \frac{q}{EA}\left(Lx - \frac{x^2}{2}\right) \tag{39}
    $$
    """).style({"--eq-gap": "-0.5em"}),
        ]
    )


@app.cell
def _(A, E, F_peso, K, L, mo, np, plt, q, u_peso, x_nos):
    apoio = np.array([0])  # Deslocamento prescrito u(0) = 0

    # Impõe u(0)=0 e resolve o sistema com o carregamento de peso próprio.
    # u_peso = solve(*condense(K, F_peso, D=apoio))
    reacao_peso = (K @ u_peso - F_peso)[0]
    x_fino = np.linspace(0, L, 201)
    u_exato = q / (E * A) * (L * x_fino - x_fino**2 / 2)
    u_exato_nos = q / (E * A) * (L * x_nos - x_nos**2 / 2)
    # A deformação e a tensão do elemento linear são constantes por elemento.
    deformacao = np.diff(u_peso) / np.diff(x_nos)
    normal_mef = E * A * deformacao
    print('Deslocamentos nodais (mm):', u_peso * 1000)
    print('Esforço normal por elemento (N):', normal_mef)
    print(f'Reação no engaste: {reacao_peso:.2f} N; peso total: {F_peso.sum():.2f} N')
    print(f'Deslocamento da ponta: MEF = {u_peso[-1]*1000:.6f} mm; '
          f'analítico = {u_exato_nos[-1]*1000:.6f} mm')
    print(f'Erro máximo nos nós: {np.max(np.abs(u_peso - u_exato_nos)):.3e} m')

    _fig = plt.figure()
    plt.plot(x_fino, u_exato * 1000, label='Analítico')
    plt.plot(x_nos, u_peso * 1000, 'o--', label='MEF linear')
    plt.xlabel('$x$ (m)')
    plt.ylabel('Deslocamento (mm)')
    plt.legend()
    plt.grid(ls=':')
    mo.hstack([_fig, mo.md(r"""
    Neste caso, os deslocamentos nodais coincidem com os analíticos, mas a solução linear por partes não reproduz a curvatura entre os nós

    Isso ocorre porque o esforço normal do MEF é constante em cada elemento e coincide com o valor analítico no seu ponto médio; o diagrama analítico varia continuamente.""")], widths=[1, 1])


@app.cell(hide_code=True)
def _(A, E, F_peso, K, L, L_e, h8, mo, n_nos, np, plt, q, slide, x_nos):
    # Solução por MEF e esforço normal em cada elemento: N = EA · du/dx
    _u_mef = np.zeros(n_nos)
    _u_mef[1:] = np.linalg.solve(K[1:, 1:], F_peso[1:])
    _N_mef = E * A * np.diff(_u_mef) / L_e
    _x_meio = (x_nos[:-1] + x_nos[1:]) / 2

    _fig, _ax_normal = plt.subplots(1, 1, figsize=(8, 4.5))

    # --- Direita: diagrama de N ---
    _x = np.linspace(0, L, 101)
    _N_exata = q * (L - _x)
    _ax_normal.plot(_N_exata, _x, color='darkorange', label='Analítico')
    _ax_normal.fill_betweenx(_x, 0, _N_exata, color='darkorange', alpha=0.2)
    _ax_normal.stairs(_N_mef, x_nos, orientation='horizontal', baseline=None,
                      color='dodgerblue', lw=2.5, label='MEF')
    _ax_normal.set(xlabel='$N$ (N)', title='Esforço normal')
    _ax_normal.grid(ls=':')
    _ax_normal.legend(loc='upper right', fontsize=8)
    _ax_normal.set_ylabel('$x$ [m]')

    # Plot mesh vertically at x=0:
    plt.plot(np.zeros_like(x_nos), x_nos, "o-", c="dodgerblue", lw=3, ms=8,
             markerfacecolor="dodgerblue", markeredgecolor='k', label='Nós')

    mo.vstack(
        [
            slide(h8),
            mo.md(r"""

    Observe os valores analíticos e de elementos finitos para o esforço normal:
    """).style({"--eq-gap": "-0.5em"}), mo.center(_fig)
        ]
    )


@app.cell
def _(h8, mo, slide):
    mo.vstack(
        [
            slide(h8),
            mo.md(r"""E o que acontece se aumentarmos ou diminuirmos o número de elementos da malha?
    """).style({"--eq-gap": "-0.5em"})
        ]
    )


@app.cell
def _(mo):
    n_comparacao = mo.ui.slider(
        start=1,
        stop=30,
        step=1,
        value=5,
        debounce=True,
        show_value=True,
        # include_input=True,
        label="Número de elementos da malha: ",
    )
    return (n_comparacao,)


@app.cell
def _(
    A,
    Basis,
    BilinearForm,
    E,
    ElementLineP1,
    L,
    MeshLine,
    asm,
    condense,
    np,
    peso,
    solve,
):
    @BilinearForm
    def rigidez(u, v, w):
        return E * A * u.grad[0] * v.grad[0]

    def resolver_malha_comparacao(n_elementos):
        # Monta e resolve o problema de peso próprio para uma malha uniforme.
        malha = MeshLine(np.linspace(0, L, n_elementos + 1))
        base = Basis(malha, ElementLineP1())
        K_malha = asm(rigidez, base)
        F_malha = asm(peso, base)
        deslocamentos = solve(*condense(K_malha, F_malha, D=np.array([0])))
        return malha.p[0], deslocamentos

    return (resolver_malha_comparacao,)


@app.cell
def _(A, E, L, np, q):
    # A solução analítica independe do controle deslizante.
    x_exato_cmp = np.linspace(0, L, 1001)
    u_exato_cmp = q / (E * A) * (L * x_exato_cmp - x_exato_cmp**2 / 2)
    return u_exato_cmp, x_exato_cmp


@app.cell
def _(n_comparacao, resolver_malha_comparacao):
    # A mudança do slider recalcula apenas a solução da malha variável.
    nos_variavel, u_variavel = resolver_malha_comparacao(n_comparacao.value)
    return nos_variavel, u_variavel


@app.cell
def _(
    mo,
    n_comparacao,
    nos_variavel,
    np,
    plt,
    u_exato_cmp,
    u_variavel,
    x_exato_cmp,
):
    fig_int, ax_int = plt.subplots(figsize=(9, 5))
    _u_h = np.interp(x_exato_cmp, nos_variavel, u_variavel)
    e_L2 = np.sqrt(np.trapezoid((_u_h - u_exato_cmp)**2, x_exato_cmp))
    _e_rel = e_L2 / np.sqrt(np.trapezoid(u_exato_cmp**2, x_exato_cmp))
    ax_int.plot(x_exato_cmp, u_exato_cmp * 1000, 'k--', lw=2, label='Analítico')
    ax_int.plot(nos_variavel, u_variavel * 1000, color='darkorange', lw=1.5,
             marker='o', markersize=4, label=f'MEF: {n_comparacao.value} elementos')
    ax_int.set(xlabel='$x$ (m)', ylabel='Deslocamento (mm)', title='Deslocamento do cabo')
    ax_int.text(0.98, 0.05,
                rf"$\|e\|_{{L^2}}$ = {e_L2:.2e} m$^{{3/2}}$  (erro relativo: {_e_rel:.2%})",
                transform=ax_int.transAxes, ha='right', va='bottom',
                bbox=dict(boxstyle='round', fc='white', ec='0.7'))
    ax_int.grid(ls=':')
    ax_int.legend()
    fig_int.tight_layout()
    mo.hstack([mo.vstack([n_comparacao, mo.mpl.interactive(fig_int)]), mo.md(r"""
    <br>
    - O deslocamento do MEF é linear por trechos
    - Ao aumentar o número de elementos, a solução se aproxima da curva analítica
    - Neste problema, os deslocamentos nos nós coincidem com os valores analíticos, tendo apenas diferenças de arredondamento numérico.""").style({"text-align": "left"})], widths=[3, 1])


@app.cell(hide_code=True)
def _(SINTESE, mo, secao, slide):
    h9 = secao("4.", "Por trás da cortina: o que o ABAQUS faz além disso", "󰒓", *SINTESE)

    mo.vstack([slide(h9), mo.md(r"""
    O que fizemos nesta aula é o **mesmo núcleo** que o ABAQUS usa: funções de forma, matriz de rigidez do elemento, montagem, condições de contorno e o sistema $\mathbf{K}\mathbf{u}=\mathbf{F}$.

    As diferenças estão em como cada etapa é **generalizada** e **automatizada**:
    """).style({"--eq-gap": "-0.5em"})])
    return (h9,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    | | **Nesta aula** | **No ABAQUS** |
    |---|---|---|
    | **Matriz de rigidez** | Deduzida da física: a barra como mola, $N = EA\,\Delta u/L_e$ | Princípio dos trabalhos virtuais: $\mathbf{K}^{(e)}=\int \mathbf{B}^T\mathbf{D}\,\mathbf{B}\,dV$, integrada numericamente (quadratura de Gauss) no elemento de referência $\xi\in[-1,1]$ |
    | **Solução** | $\mathbf{K}\mathbf{u}=\mathbf{F}$, resolvido uma vez | _Standard_: resíduo $\mathbf{R}(\mathbf{u})=\mathbf{F}_{ext}-\mathbf{F}_{int}(\mathbf{u})=\mathbf{0}$ por Newton-Raphson, em incrementos (no caso linear, converge em 1 iteração). _Explicit_: integração no tempo, sem $\mathbf{K}$ global |
    | **Elementos** | Linha linear, 1 grau de liberdade por nó | Equivalente: T3D2 (3 GL por nó); além de integração reduzida, elementos híbridos, quadráticos... |
    | **Condições de contorno** | Eliminação das linhas e colunas dos nós prescritos | Também elimina os GL prescritos; restrições e contato usam eliminação, multiplicadores de Lagrange ou penalidade |
    """)


@app.cell(hide_code=True)
def _(h9, mo, slide):
    mo.vstack([slide(h9), mo.md(r"""
    | | **Nesta aula** | **No ABAQUS** |
    |---|---|---|
    | **Tensões** | $\sigma$ constante em cada elemento, a partir de $(u_1-u_0)/L_e$ | Calculadas nos **pontos de integração**; o contorno "suave" do _Viewer_ é extrapolado para os nós e promediado (pós-processamento!) |
    | **Cargas distribuídas** | Forças nodais equivalentes $\int \phi_i\,q\,dx$ | **Igual!** É o que fazem `*DLOAD` e `GRAV` |
    | **Exatidão nos nós** | Valores nodais iguais aos analíticos | Propriedade especial do elemento linear em 1D: em malhas 2D/3D, os nós também carregam erro de discretização |
    | **Detalhes práticos** | SI explícito, índices a partir de 0, `np.linalg.solve`, $\mathbf{R}=\mathbf{K}\mathbf{u}-\mathbf{F}$ | Sem unidades (consistência é sua!), índices a partir de 1, _solver_ esparso, reações na saída `RF` |
    """).style({"--eq-gap": "-0.5em"})])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    <mark>O ABAQUS não faz nada "mágico": ele generaliza, para qualquer geometria e material, o mesmo caminho que percorremos à mão.</mark>
    """)


@app.cell
def _(encerramento):
    encerramento()  


if __name__ == "__main__":
    app.run()
