# Contexte du système (C4 niveau 1)

`triage` reçoit les tickets des clients d'un site e-commerce, décide pour chacun d'une réponse automatique, d'un brouillon à valider ou d'une escalade, et s'appuie sur trois systèmes qu'il ne développe pas.

## Diagramme

Contexte du système `triage`, vue de l'extérieur :

```mermaid
flowchart TB
    customer(["Client du site<br/>[Personne]<br/>Pose une question sur sa commande"])
    agent(["Agent support<br/>[Personne]<br/>Valide les brouillons, corrige les qualifications"])
    admin(["Administrateur<br/>[Personne]<br/>Active les politiques, rejoue les messages en échec"])

    triage["triage<br/>[Système logiciel]<br/>Qualifie chaque ticket, prend la décision de tri, répond ou escalade"]

    erp["ERP e-commerce<br/>[Système externe]<br/>Commandes et remboursements, simulé par fake-erp"]
    llm["Fournisseurs LLM cloud<br/>[Système externe]<br/>Decisions API et LLM génératif"]
    ollama["Ollama<br/>[Système externe]<br/>Petit modèle local sur le GPU de l'hôte"]
    mail["Serveur de messagerie<br/>[Système externe]<br/>Mailpit en développement"]

    customer -->|"soumet un ticket"| triage
    agent -->|"valide les brouillons et corrige"| triage
    admin -->|"active les politiques, rejoue les DLQ"| triage
    triage -->|"consulte les commandes, demande un remboursement"| erp
    triage -->|"pose des questions, demande des rédactions"| llm
    triage -->|"pose des questions"| ollama
    triage -->|"envoie les réponses"| mail
    mail -->|"livre les réponses"| customer

    classDef person fill:#dbe9f6,stroke:#1f4e79,color:#000
    classDef system fill:#1f4e79,stroke:#0b2540,color:#fff
    classDef external fill:#eeeeee,stroke:#555555,color:#000,stroke-dasharray:5 5
    class customer,agent,admin person
    class triage system
    class erp,llm,ollama,mail external
```

Lecture : trois rôles humains utilisent `triage` ; le système sort vers l'ERP, deux familles de modèles et un serveur de messagerie. Le diagramme compte 8 relations.

## Légende

| Forme | Élément |
| --- | --- |
| Rectangle arrondi, fond clair | Personne (un rôle, pas un individu) |
| Rectangle foncé | Le système documenté |
| Rectangle gris en pointillés | Système externe, que le projet ne développe pas |
| Flèche | Relation dans un seul sens, libellée par un verbe |

## Choix de modélisation

- **ERP** : `fake-erp` est écrit dans le dépôt (`tools/fake_erp/`), mais il remplace un système externe. Il est donc dessiné comme externe.
- **Ollama** : il tourne sous Windows, hors du cluster, et le projet ne le développe pas. Il est externe au même titre que les fournisseurs cloud.
- **Tenants** : chaque tenant est un site e-commerce client. Le diagramme montre ses personnes, pas le tenant lui-même.

## Pour aller plus loin

- [Conteneurs (C4 niveau 2)](containers.md)
- [Vue d'ensemble du produit](overview.md)

*Dernière revue : 2026-12-06*
