# [EN]

----------------------

# [FR]

----------------------

Git du projet Autonomous Aerial Robots

## Objectifs

L'objectif de ce projet est d'utiliser un drone Crazyflie 2.X pour faire les tâches suivante.

1. Décoller et se stabilliser
2. Avancer en suivant un trajet prédéfini en forme de cercle/ou carré
3. Utiliser un AI-Deck pour repérer une marque au sol.
4. Le drone doit alors réussir à se poser sur la marque

## Matériel

### Software

Logiciel de simulation : CrazySwarm 2
Conteneurisation : Docker

### Hardware

Drone Crazyflie 2.X

| Decks d'extensions | Rôle |
| ------------------ | ---- |
| AI Deck | Repérer le marquage au sol via sa caméra intégrée |
| Flow Deck | Aider l'IMU à rester en vol stationnaire sans dérive |

## Réalisation

Phase de simulation puis plus tard tests en physique

## Setup

### Installation (à faire une fois)

L'image Docker contient ROS 2 Jazzy, Crazyswarm 2 (tag 1.0.7) et les bindings Python du firmware Crazyflie 2025.02.

Prévoir environ 15 Go de libre pour le premier build.

```bash
./docker/install-docker.sh
```

Le script installe Docker s'il manque, construit l'image, puis vérifie que `cffirmware`, `crazyflie_sim` et `crazyflie_examples` sont là.

Si tout est ok, fermer et rouvrir sa session (ou redémarrer PC), et vérifier que `docker` apparait quand vous tapez la commande

```bash
groups
```

### Lancement

Depuis la racine du dépôt (là où se trouve `docker-compose.yml`). Les mêmes commandes servent en simulation et en vol réel. Deux mots changent : `backend` dans le premier terminal, et `-m` dans le second.

```bash
cd <PATH_OF_THE_PROJECT>/AutonomousAerialRobots/
xhost +SI:localuser:root
export XAUTHORITY_FILE="${XAUTHORITY:-$HOME/.Xauthority}"
docker compose run --rm --name aar-crazyswarm crazyswarm
```

Le dépôt est monté sur `/ws`. Le conteneur est privilégié dans `docker-compose.yml`, ce qui laisse la Crazyradio visible. Sans radio branchée, la simulation utilise la même commande.

Dans ce **premier terminal**, `backend:=sim` lance le simulateur. Pour le vrai drone, la même ligne avec `backend:=cflib`. Le Flow Deck est monté, le drone est allumé, et `uri` dans `config/crazyflies.yaml` est son adresse. On attend que le serveur affiche `aar_drone` avant de continuer.

```bash
ros2 launch crazyflie launch.py backend:=sim mocap:=false rviz:=True teleop:=false crazyflies_yaml_file:=/ws/config/crazyflies.yaml
```

Dans un **deuxième terminal**, `-n` est le trajet (`basic` ou `square`) et `-m` vaut `sim` ou `real`. Les deux vont ensemble : `sim` avec `backend:=sim`, `real` avec `backend:=cflib`.

```bash
docker exec -it aar-crazyswarm bash
python3 /ws/flight/flight.py -n basic -m sim
```
