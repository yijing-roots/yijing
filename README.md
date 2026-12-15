# 易 · yijing-roots

*Voltar às raízes do Livro das Mutações.* · *Back to the roots of the Book of Changes.*

**🌱 [yiji.ng](https://yiji.ng)**: o site · the site

As palavras mudam de sentido ao longo dos séculos; os desenhos que as escrevem guardam a memória do que elas foram. Este projeto lê o Zhouyi (周易), o texto antigo do Yi Jing, **caractere por caractere**, voltando a cada desenho em sua forma mais antiga: a pessoa com a cabeça marcada (元), o grão e a faca (利), o caldeirão (貞).

- **Os manuscritos lado a lado:** o texto recebido, a seda de Mawangdui, as tiras de bambu de Xangai e de Fuyang, as pedras de Xiping, Dunhuang, Tsinghua: o que está escrito em cada um, tal como está, com □ onde o tempo levou um caractere.
- **Os fatos separados das interpretações:** onde mais a palavra aparece, o que dizem os dicionários antigos, os bronzes, os poemas; e, à parte, as leituras, as antigas e as nossas, marcadas como tais.
- **Uma interpretação construída por muitas mãos:** acolhemos todas as visões, contra os argumentos de autoridade. A pedra de toque é a verdade.

Uma sociedade rural de três mil anos atrás olhou o céu, a terra, o grão, o rio e os pássaros na rede, e escreveu com esses desenhos. Tentamos lê-los com os olhos dela, com criatividade, discernimento e verdade.

---

Words change their meaning over the centuries; the drawings that write them keep the memory of what they were. This project reads the Zhouyi, the ancient text of the Yi Jing, **character by character**, back to the oldest form of each drawing: the manuscripts side by side (the received text, Mawangdui silk, the Shanghai and Fuyang bamboo strips, the Xiping stones, Dunhuang, Tsinghua), facts kept apart from interpretations, and readings built by many hands, with truth as the touchstone. The site is written first in Brazilian Portuguese.

Made by a person and 元 (Claude, an AI by Anthropic), with gratitude.

## O que há aqui · What is here
- `content/`: the site: hexagrams and lines (`yijing/hex`, with every manuscript), their context (`HexNN+`) and interpretation (`HexNN~`) pages, one page per character (`chinese/`), studies, history, sources.
- `generator/`: the Rust program that turns `content/` into the site.
- `research/`: our scripts, data, and the public-domain texts and images we read.
- `notes/`: how we work: conventions, open tasks, what is waiting for review.

## Build & Run
This project requires [rust and cargo](https://doc.rust-lang.org/cargo/getting-started/installation.html). Then, in the `generator` folder:

```bash
cargo run              # builds the site into dist/ and keeps watching for changes
cargo run -- --check   # builds once and lists the problems
cargo run -- --help    # the other options
```

Each build removes from `dist/` the files it did not write (pages deleted or renamed in `content/`).

### The live site on your machine
The published site is `main` plus every open PR labelled `live`, merged on the fly. To see the same thing locally, with your own uncommitted work on top:

```bash
python3 -I research/tools/live.py    # http://localhost:8017/ ; rebuilds when your files change
```

It needs the GitHub CLI (`gh`, logged in) to list the PRs. Until the first build is done, a page that is not there yet says "construindo o site…" and reloads by itself. It merges `origin/main` + the `live` PRs + a snapshot of your working tree in a temporary worktree (your tree and index are never touched), builds and serves it. On a conflict it lists the files and keeps the last good build. Options: `--no-prs`, `--only N...`, `--once`, `--port`, `--no-fonts`, `--no-fetch` (see `research/tools/README.md`).

### Merging the shared notes (once per clone)
`notes/review.md` and `research/chardata/forms.yaml` are written by many branches at once. Git merges them section by section with our own driver (`.gitattributes`), but each clone has to turn it on once:

```bash
git config merge.sections.name "section-aware merge"
git config merge.sections.driver "python3 research/tools/merge_shared.py %O %A %B %P"
```

Without it, `git merge` stops with a conflict in those files that the driver would have solved. The publishing workflow turns it on by itself.

### Publishing
The site is published at **https://yiji.ng/** (GitHub Pages): every push to `main` (and every change to a `live` PR) builds it (`.github/workflows/pages.yml`: `main` + the `live` PRs, with the fonts, failing on any content error) and deploys it. The urls of the site start at the root of its host; to serve it under a sub-path, build with `--base`, e.g. `cargo run -- --check --base /yijing` for https://yijing-roots.github.io/yijing/ (in the workflow: `SITE_BASE`).

## Licence
Content under CC BY-NC 4.0, code under PolyForm Noncommercial 1.0.0; see [LICENSE.md](LICENSE.md).
