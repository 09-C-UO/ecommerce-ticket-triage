# 0009. Démarrer Kubernetes sur k3d en local, puis k3s sur VPS

- Statut : Accepté
- Date : 2026-12-06

## Contexte et problème

Apprendre Kubernetes est un objectif du projet. Le cluster local tourne dans WSL2 avec 10 Go de RAM pour toute la pile. Il faut ensuite un vrai cluster multi-nœuds, à petit coût.

## Critères de décision

- Mêmes manifests et charts Helm en local et sur VPS.
- Empreinte mémoire faible.
- Un vrai cluster multi-nœuds à terme, sans service managé payant.

## Options considérées

### kind ou minikube en local, Kubernetes managé ensuite

- Pour : très répandus, bien documentés.
- Contre : deux distributions différentes entre local et cible ; coût mensuel d'un service managé.

### k3d en local, k3s sur deux ou trois VPS

- Pour : la même distribution certifiée partout ; k3s fournit Traefik ; serveur et agent tiennent dans 0,6 à 0,8 Go.
- Contre : k3s embarque des choix par défaut (Traefik, stockage local) qui diffèrent d'un cluster managé.

## Décision

Le projet démarre sur k3d (k3s dans Docker) en local, puis passe sur k3s installé sur deux ou trois petits VPS. Les valeurs Helm diffèrent par environnement : `values-local.yaml` et `values-vps.yaml`.

## Conséquences

### Positives

- Un seul ensemble de charts à maintenir.

### Négatives

- Le GPU dans le cluster (NVIDIA device plugin) reste fragile sous WSL : il est repoussé après J7.

## Liens

- [Kubernetes](../architecture/kubernetes.md)
- [Environnement local](../architecture/local-environment.md)
