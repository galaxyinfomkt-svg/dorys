# Brief do redator: texto próprio das páginas do Dory's Cleaning Services (fase 2, 22/12/2026)

Site: doryscleaningservices.com. Empresa de limpeza de ambientes de saúde (clínicas, consultórios, odontologia, urgent care, casas de repouso, skilled nursing, assisted living) em 109 cidades de Massachusetts, base em Marlborough. Cliente pede: cada página mais de 90% diferente de TODAS as outras do site, texto robusto, profissional, de especialista, "como o melhor contratado pela Casa Branca". Nada inventado.

## O que você entrega
Um arquivo JSON por página em `~/repos/dorys/data/local/<rel>.json`, onde `<rel>` é o caminho da página sem domínio
(ex.: `services/dental-office-cleaning/dedham-ma`, `locations/acton-ma`). Modelo pronto (leia antes de começar):
`~/repos/dorys/data/local/services/urgent-care-cleaning/wellesley-ma.json`.

Campos:
- `meta`: descrição para o Google, até 155 caracteres, cita a cidade e o serviço.
- `answer`: 2-3 frases que respondem a busca sozinhas (cidade + serviço + o ponto central). Abra cada página de um jeito diferente.
- `sections`: 3 a 5 blocos `{"heading": "...", "paragraphs": ["texto", ["item de lista", "item"], "texto"]}` (uma lista = array dentro de paragraphs).
- `faqs`: exatamente 3 `{"q","a"}` próprias da página (nada de "Do you serve X?" genérico).
- `sources`: 1 linha curta, só as fontes que você usou.
Inglês americano. Serviço×cidade: 480-680 palavras (a trava aceita 450-720). Cidade: 650-880 (aceita 600-920).
Links internos no texto em markdown `[texto](/caminho)`. Serviço×cidade precisa ter 1 link para `/services/<serviço>` e 1 para `/locations/<cidade>`; pode linkar 1-2 vizinhas `/services/<serviço>/<vizinha>` da ficha.
Página de cidade precisa de 3+ links para `/services/<serviço>/<cidade>` (serviços: ambulatory-outpatient, assisted-living-cleaning, dental-office-cleaning, medical-office-cleaning, rehabilitation-clinics, skilled-nursing, specialty-clinics, urgent-care-cleaning).

## Fatos permitidos (trava fechada)
1. Ficha da cidade: `~/repos/dorys/data/facts/<cidade>-ma.json` (população 2020, área, ZIP, condado, região, distância e direção de Marlborough, 8 vizinhas atendidas, instalações de saúde da cidade, departamento de saúde local, bloco `measured`: casas/idade/aquecimento ACS, clima NOAA (noites de geada, dias sem passar de 0 °C, chuva), altitude, concessionária de luz/gás, inventário histórico).
2. Serviço: `~/repos/dorys/data/services/_meta/<serviço>.json` (zona crítica, risco central, normas, achados de fiscalização com citação, frequências, perguntas ao fornecedor, documentação) e `_survey-findings.json`.
3. Empresa: `~/repos/dorys/data/facts/_company.json` (fundadora Jeneva Thomas, 22 anos de experiência clínica, base Marlborough, telefone (978) 307-8107, horário, 109 cidades, avaliação gratuita no local, Black-owned and women-owned).
Todo número no texto precisa estar numa dessas fichas (ou ser ano). Conta derivada: declare em `"derived": {"<numero>": "<conta>"}`.
Instalações de saúde da ficha = contexto de mercado, NUNCA clientes. Pode dizer "practices near X" ou "the X campus draws...", nunca "we clean X".

## Proibido (a trava reprova)
Preço/valor/"$", garantia, best/#1/leading/premier/top-rated, estrelas/reviews/rating, licensed/insured/insurance/certified/bonded, MBE/WBE, "our clients", depoimento, GHL, prazo de resposta ("same-day", "24/7", "within 2 hours"), travessão (—), ponto de exclamação, frases de robô (nestled, bustling, vibrant, delve, tapestry, seamless, peace of mind, world-class, cutting-edge, state-of-the-art, in today's...). Cidade que não está na ficha (só a própria, vizinhas da ficha e Marlborough).

## Como ficar >90% diferente
O medidor compara trincas de palavras (3-gramas) da página com TODAS as outras (Jaccard). Meta: pior par < 10%.
- Não reaproveite frases entre páginas, nem entre as suas. Cada página tem estrutura própria (títulos, ordem, ângulo).
- Mesmo serviço em cidades diferentes é o maior risco: as normas (OSHA 29 CFR 1910.1030, CDC, EPA List N, Joint Commission) aparecem no máximo em 1 frase curta e com palavras suas, só onde mudam o trabalho; o detalhe mora em `/services/<serviço>`.
- Mesma cidade em serviços diferentes: cada fato forte da cidade é dono de UMA página (ex.: clima/neve na página de urgent care; casas antigas/inventário histórico na de assisted living; concessionária municipal de luz na de skilled nursing; perfil de instalações na de dental). Não repita o mesmo bloco de ficha em todas.
- Nada de lista "About <city>: population, area, ZIP" em toda página. Use 2-4 fatos por página, os que mudam o trabalho.
- Fale como especialista do ofício: superfícies críticas, sequência, produto x tempo de contato (wet time), quem faz o quê (clínico x limpeza), documentação, erros comuns, o que perguntar no orçamento. Tom de orientação ("ask for...", "the scope should...") quando for prática, sem inventar fato da empresa.

## Antes de devolver
Para cada página, rode e corrija até passar:
`cd ~/repos/dorys && python scripts/conteudo/trava.py services/<serviço>/<cidade> ...`
Depois rode o medidor do seu lote (precisa render antes):
`python scripts/conteudo/render.py --only services/<serviço>/<cidade> ... && python scripts/conteudo/mede.py --base ~/repos/_indexacao/fase2/dorys-tmp/base.json --list 80`
Reescreva qualquer página sua com pior par >= 9% (margem). Não mexa em arquivos fora de `data/local/` e `data/render/`. Não rode npm, build, git commit ou push.
Leia cada página pronta como revisor exigente: inventado, promessa, número sem ficha = reescrever.
