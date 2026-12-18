# Skills Kom360 pour Claude

[English version](README.md)

Neuf Agent Skills qui apprennent à Claude à faire du community management **avec Kom360** : la mémoire de vos comptes sociaux (cibles, règles par compte, plafonds du jour, journal, posts à valider, stratégie éditoriale, tâches), servie à votre IA par le serveur MCP de Kom360.

Les skills suivent la logique de Kom360 : le serveur fait respecter les règles, une personne valide, l'IA propose, et chaque geste est réservé avant d'être fait puis inscrit au journal. Elles ne publient jamais un post non validé, n'appliquent jamais d'elles-mêmes une règle ou un changement de stratégie, et s'arrêtent sur un arrêt d'urgence ou un abonnement en lecture seule.

Les consignes des skills sont rédigées en anglais (lu par l'IA) ; elles demandent à l'IA de parler à la personne dans sa langue et d'écrire les textes publics dans la langue du compte.

## Les skills

| Skill | Ce qu'elle fait | Outils Kom360 |
|---|---|---|
| [kom360-starting-the-day](skills/kom360-starting-the-day/SKILL.md) | Ouvre une séance de travail et dit ce qui est à faire aujourd'hui. Ne lance rien. | `get_status`, `get_onboarding`, `declare_instance`, `get_context`, `report_ai_quota`, `get_tasks_due`, `get_revision_requests`, `get_publications_due` |
| [kom360-drafting-posts](skills/kom360-drafting-posts/SKILL.md) | Propose des idées légères, puis rédige une variante par réseau selon la stratégie, la charte et les règles du compte, et la soumet à validation. | `get_context`, `get_inspiration_sources`, `record_source_check`, `propose_post_idea`, `get_tasks_due`, `start_job`, `get_brief`, `submit_post`, `request_media_preview_upload`, `confirm_media_preview`, `finish_job` |
| [kom360-checking-posts](skills/kom360-checking-posts/SKILL.md) | Grille de 24 points avant soumission : sujets interdits, règles du compte, faits vérifiables, langue, longueur, voix, droits des médias, horaire. | `get_brief`, `get_context` |
| [kom360-running-engagement](skills/kom360-running-engagement/SKILL.md) | Passage d'engagement prudent : réserver chaque geste, respecter plafonds et refus, inscrire chaque issue. | `report_ai_quota`, `get_tasks_due`, `start_job`, `get_brief`, `reserve_action`, `record_action`, `propose_target`, `submit_finding`, `record_audience`, `record_post_metrics`, `report_incident`, `finish_job` |
| [kom360-revising-and-publishing](skills/kom360-revising-and-publishing/SKILL.md) | Répond aux mémos de correction, publie seulement ce que Kom360 donne comme dû, inscrit chaque publication. | `report_ai_quota`, `get_revision_requests`, `submit_post_revision`, `propose_post_idea`, `request_media_preview_upload`, `confirm_media_preview`, `get_publications_due`, `record_publication`, `report_incident` |
| [kom360-weekly-review](skills/kom360-weekly-review/SKILL.md) | Bilan hebdomadaire sourcé à partir des statistiques, du journal et des parts par pilier. Lecture seule. | `get_status`, `get_context`, et les lectures REST de Kom360 (`/stats`, `/jobs`, `/actions`, `/strategy`) |
| [kom360-proposing-changes](skills/kom360-proposing-changes/SKILL.md) | Transforme des faits répétés en propositions (règle, bloc de stratégie, apprentissage, tâche, cible) qu'une personne accepte ou écarte. | `propose_rule`, `propose_strategy_change`, `propose_learning`, `propose_task`, `propose_target`, `get_brief` |
| [kom360-watching-the-website](skills/kom360-watching-the-website/SKILL.md) | Veille du site : un Lighthouse lancé sur le poste, et les questions suivies posées aux moteurs d'IA pour voir si le site est cité. | `get_tasks_due`, `start_job`, `get_context`, `record_site_audit`, `record_geo_probe`, `propose_geo_question`, `finish_job` |
| [kom360-moderating-a-community](skills/kom360-moderating-a-community/SKILL.md) | Modère une communauté que l'organisation administre : relève demandes d'adhésion, publications en attente et signalements avec une décision proposée, alerte une personne dans le doute, n'exécute que les cas décidés. Jamais de sanction sans une personne. | `get_tasks_due`, `start_job`, `get_brief`, `submit_community_case`, `raise_community_alert`, `reserve_community_action`, `record_community_action`, `report_incident`, `finish_job` |

Chaque skill porte les mêmes garde-fous ([shared/guardrails.md](shared/guardrails.md)) : accepter les refus, s'arrêter sur les pauses d'urgence et sur `billing.read_only`, pas de réponse du serveur = pas de geste, ne jamais inventer un identifiant, parler la langue de la personne et écrire dans celle du compte.

## Avant de commencer

1. Une organisation Kom360, avec au moins un compte social et ses règles réglées (sinon le serveur répond `no_policy`).
2. Un client MCP branché sur le serveur MCP de Kom360, `https://mcp.kom360.com`, de l'une de deux façons :
   - **connexion OAuth** : le client s'enregistre, vous vous connectez à Kom360 et l'autorisez sur l'écran de consentement, ce qui lui donne une instance d'IA dans Kom360 ;
   - une **clé d'instance d'IA** (`k360_...`), créée dans l'App Kom360 (Instances d'IA). Elle n'est montrée qu'une fois.

   Les droits de l'instance décident de ce que les skills peuvent faire : `read` (état, bilans), `gestures` (passages, gestes, relevés, propositions de règle), `posts` (rédaction, révision, publication, propositions de stratégie).
3. Pour les lectures REST (bilan hebdomadaire, repli pour la stratégie) : une clé `k360_`. Une connexion OAuth n'ouvre que le MCP, pas l'API REST.

Dans les skills, les outils s'écrivent `Kom360:nom_outil`. Dans Claude Code, ils s'affichent `mcp__kom360__nom_outil` quand le serveur est ajouté sous le nom `kom360`.

## Installer dans Claude Code

Brancher le serveur MCP, soit par OAuth (lancer ensuite `/mcp` dans Claude Code et se connecter) :

```
claude mcp add --transport http kom360 https://mcp.kom360.com
```

soit avec une clé d'instance (la clé reste hors de tout dépôt git) :

```
claude mcp add --transport http kom360 https://mcp.kom360.com --header "Authorization: Bearer k360_..."
```

Puis copier les skills :

- pour soi, dans tous les projets : `~/.claude/skills/<nom-de-la-skill>/SKILL.md`
- pour un projet, partagé avec l'équipe par git : `.claude/skills/<nom-de-la-skill>/SKILL.md`

```
git clone https://github.com/Meridian-Synergy/kom360-skills.git
mkdir -p ~/.claude/skills
cp -r kom360-skills/skills/* ~/.claude/skills/
```

Claude Code prend en compte les changements de skills à chaud ; si une nouvelle skill n'apparaît pas, lancer `/reload-skills`. Une skill se déclenche quand sa description correspond à la demande, ou par son nom (`/kom360-starting-the-day`).

Le bilan hebdomadaire lit l'API REST de Kom360 avec `curl` : exporter une clé `k360_` dans `KOM360_KEY` dans le terminal qui lance Claude Code.

## Installer dans claude.ai

Les skills personnalisées demandent l'exécution de code activée (Paramètres, Capacités). Sur les offres Team et Enterprise, un propriétaire peut devoir autoriser les skills pour l'organisation.

1. Ajouter Kom360 comme connecteur personnalisé, URL `https://mcp.kom360.com` et se connecter à Kom360 quand c'est demandé (OAuth) ; vérifier que l'offre permet les connecteurs personnalisés.
2. Fabriquer les ZIP : `./scripts/package.sh` écrit un `dist/<nom-de-la-skill>.zip` par skill, le dossier de la skill à la racine du ZIP, comme claude.ai l'exige.
3. Téléverser chaque ZIP : Personnaliser, Skills, « + », Créer une skill, Téléverser une skill (ou depuis claude.ai/plugins, selon l'interface).

Sans terminal, `kom360-weekly-review` n'atteint pas les statistiques REST : elle le dit et propose l'export CSV de l'App.

## Utiliser dans Nod

[Nod](https://github.com/n8n-io/nod), l'agent personnel de n8n Labs, importe aussi ces skills :

1. Brancher Nod sur Kom360 : dans Nod, Apps, « Connect MCP », adresse `https://mcp.kom360.com`, méthode « browser sign-in » (OAuth ; Kom360 affiche son écran de consentement). La méthode « access token » marche aussi avec une clé `k360_` ; ne pas choisir « API key », que Nod envoie dans un en-tête `X-API-Key` que Kom360 ne lit pas.
2. Dans Nod, ouvrir Settings, Skills, Import, et donner le lien d'un dossier GitHub, par exemple `https://github.com/Meridian-Synergy/kom360-skills/tree/main/skills/kom360-starting-the-day`. On peut aussi coller le contenu d'un `SKILL.md`.

Ce qu'il faut savoir de l'import de Nod :

- Il ne récupère **que `SKILL.md`**, pas les fichiers de `references/`. C'est pourquoi chaque `SKILL.md` lie ses fichiers de référence par leur adresse brute (`https://raw.githubusercontent.com/Meridian-Synergy/kom360-skills/main/...`) : l'agent peut les lire là. Ces liens fonctionnent de la même façon dans Claude Code et claude.ai.
- Il ne garde que les clés `name` et `description` de l'en-tête ; `license`, `compatibility` et `metadata` sont ignorées.
- Il accepte un corps de 20 000 caractères au plus et retire les blocs de code shell (`bash`, `sh`, `shell`, `console`, `powershell`) et les commandes en ligne. Le contrôle du format ci-dessous garde chaque `SKILL.md` dans ces limites.

## Contrôler le format

```
python3 scripts/check_skills.py         # contrôles du pack
python3 scripts/check_skills.py --fix   # recopie aussi les garde-fous communs dans chaque SKILL.md
```

Le script contrôle l'en-tête (clés permises, `name` égal au nom du dossier, minuscules et tirets, pas de mot réservé, `description` non vide, sans chevrons, 200 caractères au plus), la taille de chaque `SKILL.md`, les liens et ancres, les références à un seul niveau, une table des matières dans les références longues, les noms des outils Kom360, le bloc commun de garde-fous et l'absence de tiret cadratin. Pour Nod, il vérifie aussi que chaque `SKILL.md` reste sous 20 000 caractères, ne contient aucun bloc de code shell et lie les fichiers du dépôt par leur adresse brute (contrôlée sur le fichier local et ses ancres).

La limite de 200 caractères de la description est plus stricte que la spécification Agent Skills (1 024) : l'article d'aide de claude.ai sur les skills personnalisées annonce 200, le pack s'y tient.

Un second script, `python3 scripts/check_tool_names.py`, vérifie que chaque outil MCP de Kom360 cité dans le pack (écrit `Kom360:nom_outil`, en appel `nom_outil(`, ou entre accents graves avec le verbe d'un vrai outil) existe, et que chaque `SKILL.md` cite la version courante du guide dans `metadata.kom360-guide`. La référence est `scripts/mcp-tools.json` (40 outils, guide `2027-02-02.1`), tiré de l'API de Kom360, que la CI ne peut pas joindre. Quand le serveur MCP de Kom360 change, le régénérer depuis une copie locale de `kom360-api` :

```
python3 scripts/gen_mcp_tools.py /chemin/vers/kom360-api
```

Validateurs officiels utilisés aussi : `quick_validate.py` de [anthropics/skills](https://github.com/anthropics/skills) (skill-creator) et `agentskills validate` du paquet `skills-ref` ([agentskills.io](https://agentskills.io/specification)).

## Sources

- Spécification Agent Skills : https://agentskills.io/specification
- Documentation de la plateforme Claude, Agent Skills, vue d'ensemble et bonnes pratiques : https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Skills de Claude Code : https://code.claude.com/docs/en/skills
- Aide de claude.ai : https://support.claude.com/en/articles/12512180-using-skills-in-claude et https://support.claude.com/en/articles/12512198-creating-custom-skills
- Serveur MCP de Kom360 : `get_onboarding` rend le guide en vigueur. S'il diffère d'une skill, le guide l'emporte. Les skills suivent le guide `2027-02-02.1`.
- Retours du terrain d'un pilote : [references/terrain-correspondance.md](references/terrain-correspondance.md) dit, pour chaque leçon, quelle skill l'a reprise ou pourquoi elle reste au réglage du poste.

## Licence

MIT, voir [LICENSE](LICENSE). Kom360 est un produit de Meridian Synergy.

## Contribuer

Les corrections et améliorations sont bienvenues : voir [CONTRIBUTING.md](CONTRIBUTING.md).
