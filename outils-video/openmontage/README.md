# Test OpenMontage — Les recettes de Fafa

Branche expérimentale indépendante du site en production. Aucun média utilisateur ni secret publié.

## Démarrage
Créer un Codespace sur la branche test-openmontage et choisir la configuration Fafa - OpenMontage (test CPU) si GitHub demande quelle configuration utiliser. La commande postCreate installe les dépendances, clone le dépôt officiel, lance make setup et make preflight. Ce test n'exécute aucune génération vidéo ni location GPU. Codespaces peut consommer son quota de calcul et stockage ; vérifier le quota et arrêter l'espace après usage.

Le script peut aussi être lancé depuis un Linux doté de Python 3.10+, Node compatible, Git, Make et FFmpeg :
```bash
bash outils-video/openmontage/installer.sh
```

Lire AGENT_GUIDE.md dans le dépôt OpenMontage installé. L'inventaire preflight indique les fournisseurs réellement accessibles. Un assistant de programmation capable de lire les fichiers et exécuter des commandes est nécessaire pour piloter la production. Le GPU local ou un fournisseur de génération est nécessaire pour les animations réalistes ; le test CPU n'en fournit pas. Aucun appel payant sans autorisation explicite. Aucun résultat de génération n'est encore validé.

## Brief permanent
Recette originale 70–75 secondes, verticale 1080 × 1920, décor de cuisine fourni comme référence fixe, plaque et four inchangés, gestes sur le plan de travail à droite, mains uniquement, caméra fixe, pas de musique, voix off française synchronisée. Superposer le logo original sans le redessiner. Contrôler ingrédients, quantités, gestes, ustensiles, continuité et cuisson. Pages ingrédients et recette en fin. La vidéo de référence sert uniquement à comprendre les étapes ; créer des séquences originales. Utiliser uniquement des médias dont l'utilisation est autorisée.

Importer les fichiers de travail dans un espace non publié, hors du dépôt public. Ne jamais committer de clé, fichier .env ou vidéo de référence.
