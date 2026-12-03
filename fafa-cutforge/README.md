# Atelier Fafa-CutForge
Configuration complémentaire de CutForge et atelier FFmpeg indépendant pour les vidéos verticales. Le code est public ; les vidéos, clés et ports restent privés.

## Avant tout lancement
Sur GitHub Billing & licensing > Budgets and alerts, vérifier le quota inclus et le blocage des dépenses Codespaces à 0. Si non vérifiable, ne pas démarrer. Ne pas ajouter de moyen de paiement ni de clé API. La configuration n'est pas un blocage de facturation.

Dans Codespaces, choisir la configuration Fafa CutForge CPU et la machine à 2 cœurs. Conserver le port 8000 privé. Une fois le budget réellement vérifié, ouvrir le terminal :
```bash
cd /workspaces/Recettes-de-fafa/fafa-cutforge
bash install.sh --budget-verifie
python3 test_montage.py
python3 interface_fafa.py --budget-verifie
```
Le premier script installe le moteur CutForge dans ~/fafa-workspace, le second lance le montage FFmpeg indépendant. Le lien privé et son code de session sont affichés dans le terminal. Ouvrir ce lien sur le smartphone. Aucun service externe pour l'interface.

On peut lancer uniquement l'interface FFmpeg, sans installer CutForge, si Python 3, FFmpeg et ffprobe sont présents.
Import des clips/images, ordre, début, durée, son original ou coupé, aperçu 360p, export 1080 x 1920 MP4. Cible 65–75 secondes. Les médias et exports temporaires ne doivent jamais être commités. Télécharger avant fermeture, puis arrêter Codespaces. Le serveur ne génère pas de clips, ne reconnaît pas les gestes et n'incruste pas automatiquement le logo ; les fiches et le logo doivent être préparés dans les médias.

Montage CLI : copier manifest-exemple.json en manifest.json et adapter les chemins/durées, puis
```bash
python3 montage_fafa.py manifest.json exports/apercu.mp4 --preview
python3 montage_fafa.py manifest.json exports/final.mp4
```
Source CutForge : https://github.com/indranilbanerjee/cutforge (MIT). Installation et exécution distante à vérifier après contrôle du budget.

La source CutForge est figée au commit `2776442fd048ff65dd5edddc2a620209cdca6ee3` pour éviter les mises à jour imprévues. Le test FFmpeg utilise uniquement des médias synthétiques et vérifie les résolutions, les codecs, la durée et le décodage. Il ne valide pas à lui seul l’installation de CutForge ni la qualité visuelle d’une recette.

## Studio d'inspiration v4 (sans Codespaces)
Ouvrir https://lesrecettesdefafa-pixel.github.io/Recettes-de-fafa/fafa-cutforge/inspiration.html . Le profil Cuisine virtuelle Fafa est permanent ; les photos personnelles et le logo peuvent être importés, sauvegardés dans le navigateur ou exportés dans un projet JSON privé. Les miniatures de la vidéo tierce ne sont jamais exportées. Les prompts sont copiables plan par plan et exportables. La détection de coupures est approximative ; les gestes et quantités doivent être validés. Les photos de cuisine doivent être jointes manuellement dans Flow ; aucune génération vidéo automatique ni API payante. Le montage des clips originaux reste disponible dans l'interface Codespaces privée.
