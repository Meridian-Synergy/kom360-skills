# Retours du terrain : ce que les skills en ont fait

Un pilote a fait tourner des agents IA branchés sur Kom360, dans un navigateur, sur un poste de bureau partagé avec une personne. Chaque panne y est notée dans un registre (RX-001 à RX-046), avec des consignes proposées pour tout agent (G1 à G10). Ce tableau dit, pour chacune, où elle est passée dans ce dépôt, ou pourquoi elle n'y est pas. Les lignes sont résumées en termes génériques : aucun compte, aucune personne, aucun prospect.

Mis à jour le 18/12/2026, skills alignées sur le guide Kom360 `2027-02-02.1` (communautés : `kom360-moderating-a-community`, cas relevés par `submit_community_case`, alerte et rien d'autre dans le doute par `raise_community_alert`, gestes seulement sur un cas décidé par `reserve_community_action` et `record_community_action`, sanctions toujours décidées par une personne, Reddit et le niveau Veille en lecture seule ; avant : cibles avec langue, audience, mots-clés et nature, tri à la proposition, `links[].doubts` ; réseaux explicites d'une idée et `networks_skipped` ; ajout de variantes par le même slug (`added_variants`, `post_exists`) et mémos « tout le post » ; `outside_publish_schedule` ; heure choisie par une personne, `time_set_by_person` ; avant : veille du site : `kom360-watching-the-website`, Lighthouse du poste par `record_site_audit`, citations GEO par `record_geo_probe` sans jamais copier la réponse, `propose_geo_question` validée par l'owner, section « Site web » W4 ; avant : post épinglé : choix de l'owner, sinon le plus de j'aime, `pin_post` avant d'épingler, `record_audience.pinned`, X seulement, KT-021 lot C ; avant : accueil des nouveaux abonnés en public, `followers_seen` et `criteria.welcome`, KT-021 lot B ; avant : messages privés : réponse validée seulement, sinon `escalate_message`, KT-021 ; avant : idées en retard, `late: true`, RX-045).

## Contents
- La règle de tri
- Le registre RX
- Les consignes G
- Écart avec le guide

## La règle de tri

Ce dépôt est public et vaut pour n'importe quelle IA. Il reprend ce qui se dit **au niveau de Kom360** : quand appeler un outil, dans quel ordre, l'ordonnancement des publications, ce qu'il faut journaliser même en cas d'échec, quand s'arrêter et attendre une personne, le style des commentaires, un seul clic, le presse-papiers de la personne, la fermeture des onglets.

Il laisse au terrain ce qui est propre au poste ou à l'outillage (système, gestionnaire de fenêtres, outil de frappe, sélecteur de fichiers, veille de l'écran, permissions et lancement de l'agent, minuteur système, noms de scripts) et tout ce qui ressemblerait à du contournement de détection.

Trois issues :
- **repris dans** une ou plusieurs skills (la consigne cite sa source entre parenthèses, par exemple « terrain: RX-029 » ou « G4 ») ;
- **laissé au terrain**, avec la raison ;
- **produit** : corrigé dans Kom360 lui-même, le serveur fait respecter la règle, rien à consigner pour l'IA.

## Le registre RX

| RX | Résumé générique | Issue |
|---|---|---|
| RX-001 | Un « J'aime » sur un petit bouton raté trois fois sans trace visible | repris dans kom360-running-engagement (un seul clic, état lu avant et après, `failed_silent`) et kom360-revising-and-publishing (un seul clic sur Publier) |
| RX-002 | L'agent a utilisé « Copier le lien » et écrasé le presse-papiers de la personne | repris dans kom360-running-engagement (règles du poste partagé) et kom360-revising-and-publishing (lien lu dans la page ou l'adresse de l'onglet) |
| RX-003 | Commentaires trop longs, qui « font IA » | repris dans kom360-running-engagement (style : 2 à 6 mots, langue du compte) |
| RX-004 | Journal tenu au clavier dans un tableur, saisies abîmées | repris dans kom360-running-engagement (Kom360 est le journal, `record_action`) |
| RX-005 | Un rechargement du minuteur système a relancé un passage déjà fait | laissé au terrain : réglage du minuteur du poste (côté Kom360, un passage par créneau est déjà garanti) |
| RX-006 | Plusieurs navigateurs connectés au compte de l'agent, noms changeants | laissé au terrain : choix du navigateur propre à l'outil de l'agent |
| RX-007 | Deux verrouillages de compte après injection de fichiers et JavaScript dans la page | repris dans kom360-running-engagement (gestes par l'interface seulement, sans script ni remplissage par programme) ; la mécanique du sélecteur de fichiers reste au terrain |
| RX-008 | Permissions d'écriture de l'agent mal lues | laissé au terrain : permissions de l'agent |
| RX-009 | Fichier média hors des dossiers permis à l'agent | laissé au terrain : permissions de l'agent |
| RX-010 | Texte tapé dans une autre fenêtre que le navigateur | laissé au terrain : vérification de la fenêtre active ; la conséquence Kom360 (`report_incident` `input_misdirected`) est dans kom360-running-engagement |
| RX-011 | Saisie refusée écran éteint | laissé au terrain : veille de l'écran |
| RX-012 | Onglet introuvable à cause d'un espace insécable dans son titre | laissé au terrain : outil de frappe |
| RX-013 | Gestes faits mais jamais journalisés après une erreur de journal | repris dans kom360-running-engagement (journaliser chaque issue, rejouer `record_action` avec le même jeton) et dans les garde-fous communs |
| RX-014 | Identifiants de cibles inventés en double par les agents | repris dans les garde-fous communs (ne jamais inventer un identifiant) et kom360-running-engagement (`readable_id` donné par le serveur) |
| RX-015 | Le web d'un réseau ne permet ni vidéo d'essai ni musique | repris dans kom360-drafting-posts (`publish_via: "human_mobile"`) et kom360-revising-and-publishing (jamais publiée par l'IA) |
| RX-016 | Plafonds par défaut inventés dans le produit | repris dans kom360-starting-the-day (avant de brancher un réseau : règles posées, sinon `no_policy`) |
| RX-017 | Guide en mode assisté seulement, contraire au choix de la personne | repris dans kom360-running-engagement (`execution_mode` par compte, déjà présent) |
| RX-018 | Relevés marqués manqués avant tout branchement d'une instance | produit : Kom360 ne marque plus de manqué tant que l'instance n'a jamais tourné |
| RX-019 | Lancer l'IA toutes les 15 minutes pour demander quoi faire coûte cher | repris dans kom360-starting-the-day (appel HTTP simple à `get_tasks_due`, l'IA réveillée seulement s'il y a du travail) ; l'installation du minuteur reste au terrain |
| RX-020 | Script modifié pendant qu'il tournait | laissé au terrain : scripts du poste |
| RX-021 | Agenda par défaut qui aurait refusé les vraies plages | repris dans kom360-starting-the-day (vérifier l'agenda avant de brancher un réseau) |
| RX-022 | Un seul passage du même type par plage horaire | repris dans kom360-running-engagement (plusieurs passages par plage, `params.per_day`) |
| RX-023 | Publication sans validation activée par défaut | produit : validation par une personne par défaut ; les skills ne publiaient déjà que la liste `due` |
| RX-024 | Délai minimal qui tombait un jour non ouvré | repris dans kom360-drafting-posts (le délai saute au prochain créneau ouvert) |
| RX-025 | Cible inconnue refusée faute de règle d'approbation | repris dans kom360-starting-the-day (règle d'approbation avant de brancher un réseau) ; `propose_target` était déjà dans kom360-running-engagement |
| RX-026 | Un export déclenchait des téléchargements en série | laissé au terrain : outillage du tableur, disparu avec Kom360 |
| RX-027 | Fenêtre active illisible à cause d'une apostrophe dans un titre | laissé au terrain : outil de frappe (voir G10) |
| RX-028 | Réseau peu actif dans la niche, passages souvent vides | repris dans kom360-running-engagement (un passage vide est un résultat) |
| RX-029 | Variantes d'un post proposées la veille, toutes repoussées à la même minute | repris dans kom360-drafting-posts (proposer au moins 3 jours ouvrés avant, créneaux et écart entre variantes) |
| RX-030 | Saisie partie dans une autre fenêtre d'un tableur partagé | laissé au terrain : choix de la fenêtre ; le journal par Kom360 et `input_misdirected` sont dans kom360-running-engagement |
| RX-031 | Fenêtre de fichiers non vue, écran éteint | laissé au terrain : veille de l'écran et sélecteur de fichiers |
| RX-032 | Formats impossibles validés (sondage avec image, trop de mots-dièse) ; incident déclaré pour un problème de contenu, qui a bloqué la journée | repris dans kom360-drafting-posts, kom360-checking-posts (`format_unsupported`), kom360-revising-and-publishing (`failed` puis révision, pas d'incident) et kom360-running-engagement (incident ou pas) ; voir l'écart avec le guide plus bas |
| RX-033 | L'outil de frappe ne savait pas taper un emoji | laissé au terrain : outil de frappe |
| RX-034 | Une phase d'essai sans fin et une routine connue du seul poste : aucun suivi en trois semaines | repris dans kom360-proposing-changes (toute routine est une tâche Kom360, une phase d'essai a une date de revue), kom360-starting-the-day et kom360-running-engagement (consignes de gestes données par la tâche) |
| RX-035 | Groupes d'onglets de l'agent empilés dans le navigateur de la personne | repris dans kom360-running-engagement, kom360-drafting-posts et kom360-revising-and-publishing (fermer ses onglets, `finish_job.tabs_closed`) |
| RX-036 | Titre d'un document PDF mis dans un champ que le serveur ne gardait pas | repris dans kom360-drafting-posts (`document_title`, relire ce que le serveur a gardé) et kom360-checking-posts |
| RX-037 | Contrôle de format arrivé après la validation d'un contenu, jamais rejoué | repris dans kom360-checking-posts (ligne 24b) et kom360-revising-and-publishing (format revérifié avant de publier) |
| RX-038 | Heures choisies par une personne remplacées sans message | repris dans kom360-drafting-posts et kom360-revising-and-publishing (heure demandée rendue à la validation, relire les heures) |
| RX-039 | Clé d'occurrence mal lue, testée sur un exemple écrit à la main | laissé au terrain : script du minuteur |
| RX-040 | Connexion interactive de l'agent qui expire pour les tâches sans surveillance | laissé au terrain : lancement de l'agent |
| RX-041 | Fichier d'un carrousel annoncé déposé, absent du site | repris dans kom360-revising-and-publishing (vérifier que le réseau montre chaque média avant de publier) |
| RX-042 | Script lancé à part sans son environnement, guide non lu | laissé au terrain : scripts du poste |
| RX-043 | Routine déplacée vers une tâche Kom360 sans ses outils de geste : aucun geste de la journée | laissé au terrain : configuration des routines |
| RX-044 | Refus `runner_without_session` : les agents ne déclaraient pas la session ouverte, de peur de contourner un refus | repris dans kom360-running-engagement (vérifier puis déclarer `open_sessions`) |
| RX-045 | Étape qui attend une personne restée sans alerte avant l'échéance | côté Kom360 : courriel quotidien des cibles proposées, en plus de celui des posts |
| RX-046 | Idée proposée avec une source trop mince pour son angle : production impossible | repris dans kom360-drafting-posts (references/ideas.md : sources primaires dès la proposition) |

## Les consignes G

| G | Consigne | Issue |
|---|---|---|
| G1 | Gestes humains seulement | repris dans kom360-running-engagement (par l'interface, sans script ni injection) ; vraie fenêtre de fichiers et clavier système laissés au terrain |
| G2 | Jamais le presse-papiers de la personne | repris dans kom360-running-engagement et kom360-revising-and-publishing |
| G3 | Vérifier la fenêtre active avant de taper | laissé au terrain : outillage du poste ; la conséquence Kom360 (`input_misdirected`) est dans kom360-running-engagement |
| G4 | Un seul clic sur un bouton d'action | repris dans kom360-running-engagement et kom360-revising-and-publishing |
| G5 | Choisir son navigateur par identifiant stable | laissé au terrain : outil de l'agent |
| G6 | Minuteur léger, l'IA lancée seulement s'il y a du travail | repris dans kom360-starting-the-day (le principe) ; l'installation reste au terrain |
| G7 | Avant de brancher un réseau, vérifier règles, phase, mode, approbation, agenda | repris dans kom360-starting-the-day |
| G8 | Un passage vide est un résultat | repris dans kom360-running-engagement |
| G9 | Textes très courts, aucune formule répétée dans la journée | repris dans kom360-running-engagement |
| G10 | Tester ses outils de poste sur de vrais titres | laissé au terrain : outillage du poste |

Décompte : RX repris 24, laissés au terrain 16, produit 2 ; G repris 7, laissés au terrain 3.

## Écart avec le guide (réglé)

Le terrain (RX-032) demandait de ne pas déclarer d'incident quand la fenêtre de fichiers ne s'ouvre pas, parce que l'incident mettait l'instance en pause pour la journée. Le guide `2027-01-09.1` demandait `report_incident` `ui_unavailable`. Kom360 l'a réglé avec les niveaux d'incident (guide `2027-01-13.1`) : `ui_unavailable` et `timeout` sont des avertissements par défaut, qui n'arrêtent rien et préviennent les personnes par e-mail. Les skills suivent le guide.
