# ARENA — texto do TCC (LaTeX)

Texto do Trabalho de Conclusão de Curso **"ARENA: plataforma robótica móvel
com controle PI de corrente para navegação autônoma em ROS 2"**, de Felipe das
Neves Freire (Engenharia de Software, UnB/FCTE), escrito com a classe
[abnTeX2](https://www.abntex.net.br/) a partir do template da FGA.

O PDF compilado fica em [`main.pdf`](main.pdf).

## Estrutura

```
.
├── main.tex              # arquivo principal (ordem dos elementos e capítulos)
├── Makefile              # make, make watch, make limpar, make zerar
├── bibliografia.bib      # referências (BibTeX)
├── editaveis/            # TUDO O QUE SE ESCREVE FICA AQUI
│   ├── informacoes.tex   #   título, autor, orientadores, data, ficha catalográfica
│   ├── agradecimentos.tex, epigrafe.tex, resumo.tex, abstract.tex
│   ├── abreviaturas.tex  #   lista de siglas (ordem alfabética)
│   ├── simbolos.tex      #   lista de símbolos (ordem de aparição)
│   ├── introducao.tex    #   Cap. 1
│   ├── fundamentacao.tex #   Cap. 2 — Fundamentação Teórica
│   ├── metodologia.tex   #   Cap. 3
│   ├── proposta.tex      #   Cap. 4 — Proposta de Solução
│   └── resultados.tex    #   Cap. 5 — Resultados Parciais
├── fixos/                # layout (capa, folha de rosto, estilo, pacotes)
├── figuras/              # imagens (PNG, JPG, PDF)
├── comandosLatex.md      # instalação detalhada e erros já resolvidos
└── agent.md              # anotações do projeto (hardware, decisões, pendências)
```

## Instalação (Arch Linux)

```bash
sudo pacman -S texlive-basic texlive-latex texlive-latexrecommended texlive-latexextra \
  texlive-fontsrecommended texlive-fontsextra texlive-langportuguese texlive-langfrench \
  texlive-langspanish texlive-publishers texlive-bibtexextra texlive-pictures \
  texlive-mathscience texlive-fontutils texlive-binextra ghostscript
sudo pacman -S texstudio      # opcional: editor
```

Confira se as ferramentas estão disponíveis:

```bash
pdflatex --version && bibtex --version && latexmk --version
```

## Gerar o PDF

Pelo terminal, na raiz do repositório:

```bash
make            # compila e gera o main.pdf (roda pdflatex, bibtex e makeindex o necessário)
make watch      # fica observando: recompila sozinho a cada arquivo salvo (Ctrl+C sai)
make limpar     # apaga os arquivos auxiliares (.aux, .log, .toc...), mantém o PDF
make zerar      # apaga os auxiliares e o PDF (compilação do zero)
```

Sem o `make`, o comando equivalente é:

```bash
latexmk -pdf main.tex
```

ou, passo a passo:

```bash
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

**No TeXstudio:** abra o `main.tex`, em *Opções → Configurar TeXstudio →
Compilar* escolha **Latexmk** como compilador padrão e compile com **F5**.

### Conferir se compilou sem erros

```bash
grep -aE '^!|undefined' main.log   # não deve mostrar nada
pdfinfo main.pdf | grep Pages      # número de páginas
```

## Atualizar o texto

| Para mudar… | Edite |
|---|---|
| Título, autor, orientadores, data, assuntos da ficha | `editaveis/informacoes.tex` |
| Um capítulo | `editaveis/<capitulo>.tex` |
| Ordem dos capítulos / incluir um novo | `main.tex` (`\input{editaveis/...}`) |
| Resumo e abstract (com palavras-chave) | `editaveis/resumo.tex`, `editaveis/abstract.tex` |
| Siglas | `editaveis/abreviaturas.tex` (ordem alfabética) |
| Símbolos | `editaveis/simbolos.tex` (ordem em que aparecem no texto) |
| Referências | `bibliografia.bib` |
| Cores, fontes, títulos, capa | `fixos/estilo.tex`, `fixos/novoscomandos.tex` |

Depois de editar, rode `make` (ou deixe o `make watch` aberto).

### Referências

Acrescente a entrada no `bibliografia.bib` e cite no texto:

```latex
\cite{ogata2010}          % (OGATA, 2010)
\citeonline{ogata2010}    % Ogata (2010)
```

Só as referências citadas aparecem na lista do PDF.

### Figuras

Figura comum:

```latex
\begin{figure}[htb]
	\centering
	\caption{Legenda da figura}
	\label{fig:exemplo}
	\includegraphics[width=0.7\textwidth]{figuras/exemplo.png}
	\legend{Fonte: Autor.}
\end{figure}
```

Figura de componente (Cap. 2): enquanto o arquivo não existe, aparece um
quadro "Imagem a inserir" com o nome esperado. Basta salvar a imagem com esse
nome em `figuras/` e recompilar.

```latex
\figuracomponente{arquivo.jpg}{8cm}{Legenda}{fig:rotulo}{Autor}
```

Imagens que ainda faltam: `motor-jgb37-520.jpg`, `md10c.jpg`, `ina240.jpg`,
`bno055.jpg`, `rplidar-c1.jpg`, `astra-pro.jpg`.

### Tabelas

```latex
\begin{table}[htb]
	\centering
	\caption{Legenda da tabela}
	\label{tab:exemplo}
	\begin{tabular}{ll}
		\cabecalhotabela \textbf{Parâmetro} & \textbf{Valor} \\ \fimcabecalhotabela
		Tensão & 12~V \\
	\end{tabular}
	\legend{Fonte: Autor.}
\end{table}
```

### Referência cruzada

```latex
\label{sec:motor}               % onde está
Seção~\ref{sec:motor}           % onde cita
Eq.~(\ref{eq:pi})  Figura~\ref{fig:jetson}  Tabela~\ref{tab:esp32}
```

### Pendências no texto

Os pontos a completar estão marcados com `% TODO` (não aparecem no PDF):

```bash
grep -rn "TODO" editaveis/
```

## Versionamento (Git)

O texto fica na branch **`latex`**.

```bash
git switch latex                 # ir para a branch do texto
git pull                         # baixar as atualizações do GitHub
make                             # recompilar
git status                       # ver o que mudou
git add editaveis/introducao.tex # adicionar um arquivo
git commit -m "doc: descricao"   # registrar
git push                         # enviar para o GitHub
```

Padrão dos commits: `tipo: descricao`, em português e sem acento (`doc:`
texto, `style:` layout, `feat:` recurso novo, `fix:` correção). O PDF e os
arquivos auxiliares vão num commit separado:

```bash
git add main.pdf main.aux main.bbl main.toc main.lof main.lot main.log
git commit -m "build: pdf recompilado"
```

## Problemas comuns

| Sintoma | O que fazer |
|---|---|
| Referências aparecem como **?** | Rodar `make` (ele roda o BibTeX); no TeXstudio, usar o Latexmk |
| `File ... not found` | Conferir o caminho e o nome do arquivo (maiúsculas importam) |
| `Undefined control sequence` | Comando escrito errado ou pacote faltando; ver a linha indicada no `main.log` |
| Compilação travada em erro | `make zerar && make` |
| `babel Error: Unknown option 'french'` | `sudo pacman -S texlive-langfrench texlive-langspanish` |

Mais detalhes em [`comandosLatex.md`](comandosLatex.md).

## Licença

GPL-3.0 (arquivo `LICENSE` na branch `main`).
