# Registre Extractor (MVP)

Un petit script Python (pensé pour tourner dans une fonction serverless type Lambda, puis réutilisable dans une API) pour transformer des photos de **registres manuscrits de boutique** (ventes journalières, lignes désordonnées, ratures) en données structurées prêtes pour un CSV, un tableur (Sheets / Excel) ou une base de données.

Première version déployée avec `google-genai` et le modèle **`gemini-3.5-flash-lite`**.

## Pourquoi ce projet ?

Dans beaucoup de petits commerces, le suivi quotidien reste sur papier, même quand le reste de l'activité est déjà un peu numérique (suivi de commandes, exports, tableaux de bord). Recopier à la main prend du temps et crée des erreurs de saisie.

L'idée de ce MVP est de montrer comment un **modèle multimodal** aide sur ces environnements hybrides :
- il lit l'image et comprend la mise en page d'un tableau manuscrit;
- il respecte un schéma `{"nom_header": "type"}` fourni par l'utilisateur ;
- il met `null` quand une case n'est pas lisible, plutôt que d'inventer un chiffre.

## Script vs UI (et pourquoi pas juste Gemini dans Workspace ?)

On peut bien sûr faire une partie de ce travail directement dans une interface comme **Gemini dans Google Workspace** (ouvrir une image, demander une extraction, copier-coller dans Sheets). Pour du ponctuel ou de l'exploration, c'est super pratique.

Mais dès qu'on veut un **automatisme métier cadré** dans un espace de travail précis, **le script prend l'avantage sur l'UI** :
- **Contrat de sortie fixe :** on impose `{"nom_header": "type"}` et une passe de vérification côté code (`coerce_value` / `sanitize_rows`), au lieu de dépendre d'une mise en forme variable à la main.
- **Reproductibilité et batch :** on peut brancher le même cœur de fonction sur une file d'attente, un test `pytest` ou une route FastAPI/Flask sans cliquer partout.
- **Exemple concret :** imaginons qu'un gérant prenne 15 photos de fin de journée à la suite. Avec un script, chaque image peut passer par le même schéma, appliquer la règle `null` sur les montants douteux, ajouter un identifiant de lot/source et pousser vers un CSV ou un onglet cible — sans refaire le prompt ni vérifier à l'œil 15 réponses de chat.

## La démo (`registre-extractor-ui`)

Pour tester visuellement le flux sans obliger qui que ce soit à gérer une auth OAuth Google côté visiteur (on rappelle que le but est d'avoir un tableaur ou même une base de données), on a branché une petite démo web : **https://registre-extractor-ui.vercel.app**, et un jeu de données de test téléchargeable [ici](https://drive.usercontent.google.com/download?id=16JPYAEsWGS2Se1wU55ReoaBPAfpODSj5&export=download). Pour cette démo, l'idée est d'envoyer l'image + le schéma déclaré, de récupérer les lignes structurées et de les pousser dans un store côté navigateur pour mettre à jour un tableau. Ce qu'il faut connaitre:

- **Un fichier**: conteneur d'image specifique à un registre (par exemple les arrivée/départ du mois de janvier);
- **Une image**: image du registre;
- **Type de colonne**: date, heure, number et string; respectivement pour déclarer des colonnes contenant: une date, une heure, des nombres et des caractères (il est préférable de déclarer les numéros de téléphone comme string) 
## Extrait de l'UI
### Avant extraction
![UI avant extraction](./media/home.png)
### Après extraction
![UI après extraction](./media/exemple%20avec%20données%20extraites.png)
## Ce que fait le cœur du script (extractor.py)

- **`normalize_schema(schema_map)`** : valide le dictionnaire `{"Article": "string", "Montant": "number", ...}`.
- **`extract_ledger_rows(...)`** : appelle `gemini-3.5-flash-lite` via `google-genai` avec un schéma structuré et `temperature=0`(on ajoute pas de l'aléatoire).
- **`coerce_value` / `sanitize_rows`** : garde-fou minimal qui vérifie le type attendu et rabat sur `None` (`null`) en cas d'écart.
- **`write_results_to_csv(...)`** : export local en UTF-8 BOM (`utf-8-sig`) pour inspecter le résultat avant de passer au navigateur ou à un tableur.

## Limites assumées de cette version

- Gestion des types (l'utilisateur va devoir déclarer des types pour chaque colonne);
- Pas de gestion d'auth multi-utilisateurs Drive/Sheets dans le cœur du script (volontaire pour garder un MVP lisible).
- Les écritures manuscrites très dégradées restent à valider par un humain (`null` = à vérifier).
- Limites journalier d'appel du LLM.
