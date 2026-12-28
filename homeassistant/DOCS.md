# Flight display

## Utilisation

- **Le plan** s'ouvre avec l'entrée « Flight display » de la barre latérale. Si elle n'apparaît pas, activez « Afficher dans la barre latérale » sur la page de l'application.
- **Les paramètres** : bougez la souris sur le plan (ou touchez l'écran), une icône apparaît en haut à droite. Elle ouvre l'administration, réservée aux administrateurs de Home Assistant. Le bouton « ‹ Plan » ramène au plan.
- **Les avions vus** : pour les utilisateurs qui ne sont pas administrateurs, la même icône ouvre seulement la page « Avions vus », sans rien pouvoir modifier.
- **Le son des alertes** est joué par le navigateur. Il faut cliquer une fois sur « Activer le son des alertes ».

## Première configuration

Au premier démarrage, l'application affiche une carte d'exemple (Bordeaux-Mérignac). Deux possibilités :

- **Reprendre un Raspberry Pi** : dans son administration, Réglages, Sauvegarde, téléchargez une sauvegarde avec les mots de passe et la clé CARTO. Restaurez-la ensuite dans l'application, au même endroit, puis relancez le programme. L'historique des avions et les photos personnelles ne sont pas repris.
- **Partir de zéro** : dans Réglages, Carte et position, indiquez votre position et une clé API CARTO, puis reconstruisez la carte.

Tant que les deux installations tournent, elles interrogent toutes deux Flightradar24 depuis la même connexion : en cas d'erreurs 429, augmentez l'intervalle de requête. MQTT est désactivé pendant la reprise pour que les deux ne publient pas sur les mêmes sujets.

## Mises à jour

Elles sont proposées par Home Assistant, comme pour les autres applications. Les réglages, la carte, l'historique et les photos personnelles sont conservés, et font partie des sauvegardes de Home Assistant (sauf les photos en cache, qui se retéléchargent).

## Différences avec le Raspberry Pi

L'application n'a pas d'écran physique : la veille et le planning de l'écran, l'extinction, la température, les ports, le mot de passe et la mise à jour par GitHub n'y figurent pas.

---

## English summary

Open **Flight display** in the sidebar to see the map. Move the mouse (or touch the screen): a settings icon appears at the top right. It opens the administration for Home Assistant administrators, and only the "Aircraft seen" page, read-only, for the other users. To bring over a Raspberry Pi, export a backup from its administration (Settings, Backup) and restore it here. Updates are offered by Home Assistant and keep all your data.
