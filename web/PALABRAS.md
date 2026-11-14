# Palabras de búsqueda de irot Steerbook (web/)

Fecha de la investigación: 2026-11-13. Solo fuentes gratuitas. **Ningún volumen inventado:** el
autocompletado no da cifras, así que la columna «Volumen» dice «sin dato» en todas las filas.
Que una frase salga en el autocompletado solo prueba que alguien la escribe, no cuánto.

## Las 3 palabras principales por idioma

| Idioma | 1 | 2 | 3 |
|---|---|---|---|
| en | human oversight of AI | AI usage disclosure | Assisted-by commit trailer |
| de | menschliche Aufsicht KI | KI-Nutzung nachweisen | KI-Einsatz im Commit kennzeichnen |
| es | supervisión humana IA | declaración de uso de IA (declarar el uso de IA) | human in the loop |
| fr | déclarer l'utilisation de l'IA | human in the loop (définition) | contrôle humain IA |

Dónde se usan (título / h1 / descripción / slug / FAQ):

- en: «human oversight of AI» en título, h1 y descripción de home y de `/en/human-oversight-ai-act/`;
  «AI usage disclosure» en el kicker de `/en/assisted-by-commit-trailer/` (y «disclose AI use» en el texto de la home);
  «Assisted-by commit trailer» en título, h1 y slug de esa página. FAQ: «human in the loop», «prove human oversight».
- de: «menschliche Aufsicht … nachweisen» en título y h1 de la home; slug
  `/de/menschliche-aufsicht-ki-verordnung/`; «KI-Einsatz im Commit kennzeichnen» en título, h1 y slug de
  `/de/ki-einsatz-im-commit-kennzeichnen/`; FAQ con la consulta exacta «Kann man die Nutzung von KI nachweisen?».
- es: «supervisión humana» en h1/título de `/es/supervision-humana-ia-reglamento/` y en el título de la
  home («prueba de supervisión humana»); «Declarar el uso de IA» en título, h1 y slug de
  `/es/declarar-uso-de-ia-en-commits/`; «human in the loop» en el texto de la home y en la FAQ.
- fr: «Déclarer l'utilisation de l'IA» en título, h1 y slug de `/fr/declarer-utilisation-ia-commits/`;
  «contrôle humain» en título y slug de `/fr/controle-humain-ia-reglement/` y en el título de la home;
  «human in the loop» en el texto de la home y en la FAQ.

## Idiomas no añadidos

- **it, nl: no se añaden.** Autocompletado de Bing 2026-11-13: «human in the loop» sale (término inglés),
  pero ninguna frase en italiano u holandés sobre supervisión humana, declaración de uso de IA o
  trazabilidad de agentes devolvió sugerencias útiles (`dichiarazione uso ia`, `supervisione umana ia`,
  `menselijk toezicht ai`: vacías). Además irot.com no tiene Impressum/Datenschutz en it/nl.

## Método y límites de las fuentes

- **Google suggest (`suggestqueries.google.com`) no se pudo usar:** devuelve 403 / página «Sorry…» (captcha)
  desde esta red. 2026-11-13.
- **Bing suggest (`api.bing.com/osjson.aspx`)**: funciona; es la fuente de las filas «Bing». El
  autocompletado de DuckDuckGo (`duckduckgo.com/ac`) devolvió exactamente las mismas listas (se apoya en Bing), así que
  no cuenta como segunda fuente independiente.
- **Títulos de resultados (DuckDuckGo html, 2026-11-13)**: solo en inglés. Para de/es/fr la consulta
  falló o devolvió vacío (límite de peticiones); no hay vocabulario de la competencia en esos idiomas.
- **Búsquedas sin sugerencias** (lista vacía en Bing): `ai code attribution`, `assisted-by trailer`,
  `assisted-by commit trailer`, `ai supervision credential`, `ki nachweis mitarbeit`,
  `ki einsatz nachweisen`, `ki aufsicht nachweis`, `prueba supervisión humana ia`,
  `evidencia supervisión humana ia`, `supervisión humana agentes ia`, `preuve supervision humaine ia`,
  `supervision humaine ia`, `contrôle humain ia`, `journal agents ia`, `traçabilité agents ia`.
  Es decir: el problema concreto de Steerbook casi no tiene búsquedas con esas palabras exactas.
  La demanda real está en los términos vecinos de la tabla; el resto se gana explicando bien.
- **Títulos de artículo 14 del Reglamento (UE) 2024/1689** (human oversight / menschliche Aufsicht /
  supervisión humana / contrôle humain): de memoria, **no releído en esta sesión** (EUR-Lex no devolvió
  el texto desde esta red). Por eso las páginas no citan el texto del artículo, solo lo resumen y
  remiten a asesoramiento jurídico.

## Tabla de palabras

Fuente «Bing 13.11.» = autocompletado `api.bing.com/osjson.aspx`, mercado del idioma, 2026-11-13.
«SERP» = título de resultado de DuckDuckGo html, 2026-11-13.

### Inglés (en)

| Palabra / frase | Fuente | Fecha | Volumen | Uso |
|---|---|---|---|---|
| human oversight of ai | Bing 13.11. (`human oversight of ai`, `importance of human oversight in ai`, `eu ai act human oversight`, `ai act human oversight`) | 2026-11-13 | sin dato | título, h1, desc de home y de oversight |
| eu ai act human oversight / article 14 eu ai act | Bing 13.11. (`article 14 eu ai act`, `ai act article 14`) | 2026-11-13 | sin dato | página oversight (sección «About the AI Act»), FAQ |
| ai usage disclosure (form) | Bing 13.11. (`ai usage disclosure`, `ai usage disclosure form`, `ai use disclosure statement`) | 2026-11-13 | sin dato | kicker de trailer, home |
| ai disclosure statement | Bing 13.11. (`ai disclosure statement`, `…example`, `…for students`, `…apa`) — sobre todo contexto académico | 2026-11-13 | sin dato | no se usa tal cual (intención académica distinta) |
| disclosing use of ai / requirement to disclose the use of ai | Bing 13.11. | 2026-11-13 | sin dato | home, trailer |
| human in the loop (ai), meaning | Bing 13.11. (`human in the loop ai`, `…meaning`, `…ai act`, `…ai agents`) | 2026-11-13 | sin dato | home, FAQ |
| assisted-by commit trailer | SERP: «Assisted-by: How open source projects are drawing the line on AI…», «Assisted-by git trailer: provenance for AI-assisted commits», «Disclosing AI help in commits», «Wording AI Attribution in Commits: Co-authored-by vs Assisted-by» | 2026-11-13 | sin dato (Bing suggest vacío) | título, h1, slug de trailer |
| co-authored-by claude | Bing 13.11. (`co-authored-by claude`, `claude code disable co-authored-by`, `how to remove co authored by claude`) | 2026-11-13 | sin dato | no se usa (no es el problema que resuelve Steerbook); candidata a artículo futuro |
| ai attribution | Bing 13.11. (`ai attribution statement`, `ai attribution toolkit`) | 2026-11-13 | sin dato | no se usa |
| ai code traceability & attribution | SERP: «AI Code Traceability & Attribution \| Claude Code Guide» | 2026-11-13 | sin dato | vocabulario: attribution, traceability, disclosure |
| claude code session log / claude code commit | Bing 13.11. (`claude code session log`, `claude code commit message`) | 2026-11-13 | sin dato | how-it-works («Claude Code session logs») |
| ai agent audit trail | Bing 13.11. (`ai agent audit trail`, `ai agent audit`) | 2026-11-13 | sin dato | no se usa en título (resultados genéricos de «ai agent») |
| verifiable credentials | Bing 13.11. (`verifiable credentials issuance`, `…issuer service`) | 2026-11-13 | sin dato | verify page (texto) |
| open badges ai skills | Bing 13.11.: sin relación (insignias de scouts, Google AI badge) | 2026-11-13 | sin dato | descartada |
| ai oversight | Bing 13.11. (`ai oversight framework`, `…tools`, `…responsibilities`) | 2026-11-13 | sin dato | texto de oversight |

### Alemán (de)

| Palabra / frase | Fuente | Fecha | Volumen | Uso |
|---|---|---|---|---|
| menschliche aufsicht ki | Bing 13.11. (`menschliche aufsicht ki`; `menschliche aufsicht` → `menschliche aufsicht ki`) | 2026-11-13 | sin dato | título, h1, slug de home/oversight |
| kann man die nutzung von ki nachweisen | Bing 13.11. (`kann man die nutzung von ki nachweisen`, `kann die nutzung von ki nachgewiesen werden`, `wie kann man ki nachweisen`) | 2026-11-13 | sin dato | FAQ (pregunta exacta), «nachweisen» en título/h1 de home |
| ki nachweispflicht / ki kompetenz nachweis | Bing 13.11. (`ki nachweispflicht`, `nachweispflicht ki kompetenz`, `ki kompetenznachweis online`) — trata de formación (Art. 4), no de Steerbook | 2026-11-13 | sin dato | no se usa; FAQ aclara que no es certificado |
| ki-einsatz kennzeichnen / ki generierter code kennzeichnen | Bing 13.11. (`ki generierte inhalte kennzeichnen`, `ki kennzeichnungspflicht`, `verwendung von ki kennzeichnen`) | 2026-11-13 | sin dato | título, h1, slug de trailer |
| ki protokoll(ierung) | Bing 13.11. (`ki protokollierung`, `ki protokoll schreiben`) — sobre todo actas de reuniones | 2026-11-13 | sin dato | descartada (intención distinta) |
| human in the loop (ki) | Bing 13.11. (`human in the loop ki`, `…erklärung`, `…bedeutung`, `…auf deutsch`) | 2026-11-13 | sin dato | home (texto), FAQ |
| ki verordnung artikel 14 / 26 | Bing 13.11. (`ki verordnung artikel 14`, `…26`) | 2026-11-13 | sin dato | sección «Zur KI-Verordnung» |
| ki agenten (erklärt, erstellen) | Bing 13.11. (`ki agenten`, `ki agenten einfach erklärt`) | 2026-11-13 | sin dato | texto |

### Español (es)

| Palabra / frase | Fuente | Fecha | Volumen | Uso |
|---|---|---|---|---|
| supervisión humana ia | Bing 13.11. (`supervisión humana ia`, `la ia requiere supervisión humana`) | 2026-11-13 | sin dato | título, h1, slug de oversight; título de home |
| declaración de uso de ia / declarar uso de ia | Bing 13.11. (`declaración de uso de ia`, `declaración de uso de inteligencia artificial`, `como declarar uso de ia`, `como declarar el uso de ia en un trabajo`, `declaracion de uso de ia en tesis`) — mucho contexto académico | 2026-11-13 | sin dato | título, h1, slug de trailer |
| human in the loop (significado, español) | Bing 13.11. (`human in the loop significado`, `…español`) | 2026-11-13 | sin dato | home (texto), FAQ |
| agentes de ia | Bing 13.11. (`agentes de ia`, `agentes de ia claude`, `agentes de ia para empresas`) | 2026-11-13 | sin dato | título, texto |
| reglamento ia / artículo 14 | Bing 13.11. (`reglamento europeo sobre ia`, `artículo 50 reglamento ia`; sin sugerencia para art. 14) | 2026-11-13 | sin dato | slug de oversight («reglamento») |
| registro/auditoría/trazabilidad ia | Bing 13.11.: ambiguas (marbetes, IATF…), sin relación | 2026-11-13 | sin dato | descartadas |

### Francés (fr)

| Palabra / frase | Fuente | Fecha | Volumen | Uso |
|---|---|---|---|---|
| déclaration de l'utilisation de l'ia / comment déclarer l'utilisation de l'ia | Bing 13.11. (`déclaration de l'utilisation de l'ia`, `comment déclarer l'utilisation de l'ia`, `comment citer l'utilisation de l'ia`) | 2026-11-13 | sin dato | título, h1, slug de trailer |
| human in the loop (définition) | Bing 13.11. (`human in the loop définition`, `human in the loop francais`) | 2026-11-13 | sin dato | home (texto), FAQ |
| agent ia | Bing 13.11. (`agent ia`, `agent ia c'est quoi`, `agent ia gratuit`) | 2026-11-13 | sin dato | título, texto |
| contrôle humain ia / supervision humaine ia | Bing 13.11.: **sin sugerencias** (`contrôle humain ia`, `supervision humaine ia`: vacías; `contrôle humain de l'ia` → `loi pour contrôler l'ia`). «Contrôle humain» como título del art. 14: de memoria, no releído | 2026-11-13 | sin dato | título, slug de oversight (apuesta, sin respaldo de autocompletado) |
| humain dans la boucle | Bing 13.11.: sin relación (`être dans la boucle`, `la boucle est bouclée`) | 2026-11-13 | sin dato | se usa «human in the loop» + «l'humain dans la boucle» en el texto, no como palabra principal |
| article 14 règlement ia | Bing 13.11. (`article 14 ia act`, `article 6 règlement ia`) | 2026-11-13 | sin dato | sección «À propos du règlement sur l'IA» |
| traçabilité / journal agents ia | Bing 13.11.: sin sugerencias útiles | 2026-11-13 | sin dato | descartadas |
