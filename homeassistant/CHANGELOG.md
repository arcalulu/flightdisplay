# Journal des versions

## 1.23.0

- Nouvelle entité MQTT « Tester l'alerte » (bouton) : lance le test de 10 secondes (teinte rouge et bandeau) depuis un tableau de bord. Les entités « Avions dans la zone d'alerte » et « Alerte en cours » ne changent pas pendant le test.
- Le test d'alerte affiche la teinte rouge même quand aucun avion n'est sur la carte.

## 1.22.1

- Réglages, « Carte et position » : la carte OpenStreetMap et la recherche d'adresse fonctionnent de nouveau (« Access blocked » à la place de la carte).

## 1.22.0

- Bouton plein écran sur le plan, pour tous les utilisateurs : le plan couvre toute la fenêtre, sans le menu de Home Assistant. Le même bouton ou la touche Échap pour revenir.
- Plus aucun son dans l'application : le bouton « Activer le son des alertes », les réglages de son et les entités MQTT « Son des alertes » et « Volume des alertes » disparaissent. L'alerte visuelle reste.
- Entité MQTT « Avions dans la zone d'alerte » plus fiable pour les automatisations : publiée dans la seconde, et remise à 0 quand les sources d'avions ne répondent plus.

## 1.21.0

- Deux icônes sur le plan : « Avions vus » pour tous les utilisateurs (en lecture seule pour ceux qui ne sont pas administrateurs), et les réglages pour les administrateurs.
- L'onglet Pilotage disparaît : la coupure du son, le volume et le test du son sont dans les réglages, page « Alerte de proximité ».

## 1.20.0

- Première version de l'application Home Assistant : plan dans la barre latérale, administration réservée aux administrateurs, données conservées pendant les mises à jour.
