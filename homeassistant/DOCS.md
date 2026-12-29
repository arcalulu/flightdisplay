# Flight display

## Utilisation

- **Le plan** s'ouvre avec l'entrée « Flight display » de la barre latérale. Si elle n'apparaît pas, activez « Afficher dans la barre latérale » sur la page de l'application.
- **Le plein écran** : bougez la souris sur le plan (ou touchez l'écran), puis cliquez sur l'icône à gauche de l'avion. La même icône ou la touche Échap ramènent à l'affichage normal.
- **Les avions vus** : bougez la souris sur le plan (ou touchez l'écran), puis cliquez sur l'icône d'avion en haut à droite. Tous les utilisateurs peuvent consulter cette page ; seuls les administrateurs de Home Assistant peuvent classer ou supprimer un avion, ou ajouter une photo.
- **Les réglages** : l'icône en forme d'engrenage, à côté, réservée aux administrateurs. Le bouton « ‹ Plan » ramène au plan.
- **L'alerte de proximité** est visuelle (teinte rouge, fiche prioritaire) : l'application ne joue aucun son. Pour en jouer un sur une enceinte, activez MQTT dans les réglages et créez une automatisation sur l'entité « Avions dans la zone d'alerte », publiée même quand personne n'a le plan ouvert. L'entité bouton « Tester l'alerte » fait clignoter les plans ouverts pendant 10 secondes, sans déclencher cette automatisation.

## Première configuration

Au premier démarrage, l'application affiche une carte d'exemple (Bordeaux-Mérignac). Deux possibilités :

- **Reprendre un Raspberry Pi** : dans son administration, Réglages, Sauvegarde, téléchargez une sauvegarde avec les mots de passe et la clé CARTO. Restaurez-la ensuite dans l'application, au même endroit, puis relancez le programme. L'historique des avions et les photos personnelles ne sont pas repris.
- **Partir de zéro** : dans Réglages, Carte et position, indiquez votre position et une clé API CARTO, puis reconstruisez la carte.

Tant que les deux installations tournent, elles interrogent toutes deux Flightradar24 depuis la même connexion : en cas d'erreurs 429, augmentez l'intervalle de requête. MQTT est désactivé pendant la reprise pour que les deux ne publient pas sur les mêmes sujets. Pour l'activer sur les deux, donnez d'abord à l'application un autre préfixe des sujets et un autre nom d'appareil.

## Mises à jour

Elles sont proposées par Home Assistant, comme pour les autres applications. Les réglages, la carte, l'historique et les photos personnelles sont conservés, et font partie des sauvegardes de Home Assistant (sauf les photos en cache, qui se retéléchargent).

## Différences avec le Raspberry Pi

L'application n'a pas d'écran physique ni d'onglet Pilotage : la veille et le planning de l'écran, l'extinction, la température, les ports, le mot de passe et la mise à jour par GitHub n'y figurent pas.

---

## English summary

Open **Flight display** in the sidebar to see the map. Move the mouse (or touch the screen): icons appear at the top right. The first one shows the map in full screen (same icon or Esc to leave). The plane opens the "Aircraft seen" page, for everyone (read-only unless you are a Home Assistant administrator). The gear opens the settings, for administrators only. The proximity alert is visual only: for a sound, turn on MQTT and use an automation on the "Aircraft in the alert zone" entity. To bring over a Raspberry Pi, export a backup from its administration (Settings, Backup) and restore it here. Updates are offered by Home Assistant and keep all your data.
