# Home Assistant Cleaner

Interface d’administration Home Assistant par Solaire Domotique.

## Version 1.0.1
- Compatibilité avec l’API actuelle des panneaux personnalisés Home Assistant : enregistrement via `panel_custom.async_register_panel`.
- Enregistrement asynchrone du fichier JavaScript statique, une seule fois au démarrage de l’intégration.
- Désactivation du cache HTTP pour éviter de conserver une ancienne version du panneau après mise à jour.
- Retrait du panneau de la barre latérale lors du déchargement de la dernière entrée de configuration.

## Version 1.0.0
- Panneau dédié « Cleaner » dans la barre latérale (administrateurs).
- Deux vues : Capteurs et Automatisations.
- État, statut et durée estimée depuis la dernière activité connue.
- Suppression individuelle avec confirmation.
- Suppression par seuil de jours : aperçu des éléments puis confirmation.
- Rafraîchissement après suppression.

## Précautions importantes
- Pour les capteurs, seule l’entrée du registre d’entités est retirée. L’appareil et l’intégration restent présents ; une intégration peut recréer l’entité.
- Pour les automatisations, la suppression passe par l’API de configuration Home Assistant. Les automatisations qui ne sont pas gérées par l’éditeur UI peuvent être refusées par Home Assistant ; le panneau affiche alors l’échec.
- L’ancienneté de rapport d’un capteur n’est pas une preuve de panne : certains capteurs ne publient que lorsque leur valeur change.
- Les éléments désactivés et ceux sans date d’activité ne sont pas ciblés par le nettoyage par ancienneté.

## Installation
Dépôt HACS personnalisé, catégorie Integration. Installer la version 1.0.1, redémarrer Home Assistant et recharger l’intégration. Le panneau Cleaner est réservé aux administrateurs.
