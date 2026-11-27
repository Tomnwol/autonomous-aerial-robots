# [EN]

----------------------

# [FR]

----------------------

Git du projet Autonomous Aerial Robots

## Objectifs

L'objectif de ce projet est d'utiliser un drone Crazyflie 2.X pour faire les tâches suivante.

1. Décoller et se stabilliser
2. Avancer en suivant un trajet prédéfini en forme de cercle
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

## Setup simulateur

### Installation (à faire une fois)

L'image Docker contient ROS 2 Jazzy, Crazyswarm 2 (tag 1.0.7) et les bindings Python du firmware Crazyflie 2025.02.

Prévoir environ 15 Go de libre pour le premier build.

```bash
./scripts/install-docker.sh
```

Le script installe Docker s'il manque, construit l'image, puis vérifie que `cffirmware`, `crazyflie_sim` et `crazyflie_examples` sont là.

Si tout est ok, fermer et rouvrir sa session (ou redémarrer PC), et vérifier que `docker` apparait quand vous tapez la commande
```bash
groups
```

### Lancement du simulateur

Connexion au conteneur :

```bash
xhost +SI:localuser:root
export XAUTHORITY_FILE="${XAUTHORITY:-$HOME/.Xauthority}"
docker compose run --rm --name aar-crazyswarm -v /dev/dri:/dev/dri -v /dev/bus/usb:/dev/bus/usb crazyswarm
```

Le dépôt est monté sur `/ws`. Dans ce shell, le simulateur et RViz :

```bash
ros2 launch crazyflie launch.py backend:=sim rviz:=True teleop:=false
```
Cette première commande doit lancer le simulateur, et le drone doit être visible et immobile, au centre de l'écran.

Ensuite, il faut un deuxième terminal pour dire au drone quoi faire, on se connecte au container et puis pour tester, on peut tester l'exemple de base `hello_world`

```bash
docker exec -it aar-crazyswarm bash
ros2 run crazyflie_examples hello_world --ros-args -p use_sim_time:=true
```
