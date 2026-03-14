# Computer Use Agent

Agente de automação de navegador controlado por IA usando o **Gemini 2.5 Computer Use** da Google. Interface web estilo ChatGPT onde você descreve uma tarefa e o agente controla um Chromium real (cliques, digitação, scroll, navegação).

## Requisitos

- Python 3.9+
- [Conta Google AI](https://aistudio.google.com/) e API key do Gemini
- Chromium instalado via Playwright

## Instalação

```bash
# Clone o repositório (ou use este diretório)
cd computer-use

# Ambiente virtual (recomendado)
python3 -m venv venv
source venv/bin/activate   # Linux/macOS
# ou: venv\Scripts\activate  # Windows

# Dependências
pip install -r requirements.txt

# Instalar navegador Chromium para o Playwright
playwright install chromium
```

## Configuração

Defina sua API key do Gemini:

```bash
export GOOGLE_API_KEY="sua-chave-aqui"
```

Obtenha a chave em: [Google AI Studio](https://aistudio.google.com/apikey).

## Como rodar

### Interface web (recomendado)

```bash
python server.py
```

Abra no navegador: **http://localhost:8000**. Digite a tarefa no chat (ex: "Abra o Google e pesquise por inteligência artificial"). Um Chromium será aberto e o agente executará as ações.

### Linha de comando

```bash
python cli.py --query "Sua tarefa aqui" --initial-url "https://www.google.com"
```

## Estrutura do projeto

```
computer-use/
├── agent.py          # Agente Gemini Computer Use (loop com histórico)
├── browser.py        # Controle do navegador (Playwright)
├── server.py         # Backend FastAPI (GET / e POST /run)
├── cli.py            # CLI para rodar tarefas
├── requirements.txt
├── static/
│   └── index.html    # Interface web
└── README.md
```

## Tecnologias

- [FastAPI](https://fastapi.tiangolo.com/) – backend
- [Google Gemini API](https://ai.google.dev/gemini-api/docs) (modelo `gemini-2.5-computer-use-preview-10-2025`)
- [Playwright](https://playwright.dev/python/) – automação do Chromium

## Publicar no GitHub

1. Acesse [github.com](https://github.com) e faça login.
2. Clique em **+** → **New repository**.
3. Nome sugerido: `computer-use` (ou outro). Deixe **Public**, não marque "Add a README" (já existe).
4. Crie o repositório e rode no terminal (substitua `SEU_USUARIO` pelo seu usuário do GitHub):

```bash
cd /Users/jasonsilva/Documents/computer-use
git remote add origin https://github.com/SEU_USUARIO/computer-use.git
git branch -M main
git push -u origin main
```

Se usar SSH: `git remote add origin git@github.com:SEU_USUARIO/computer-use.git`

## Licença

MIT
