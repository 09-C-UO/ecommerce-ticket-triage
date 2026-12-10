# Event Storming du cycle de vie d'un ticket

L'Event Storming du 2026-12-06 a validé les cinq bounded contexts et déplacé deux responsabilités : `ticketing` masque les données personnelles à la réception et livre toutes les réponses. Cette page garde le résultat : la chronologie, les flux commande par commande, et les hot spots tranchés ou encore ouverts. Les décisions structurantes sont dans les ADR 0012 à 0017.

## La méthode

L'Event Storming raconte le domaine par une chronologie de faits passés, puis remonte vers ce qui les provoque. On pose d'abord les événements (vue d'ensemble), puis on ajoute pour chacun la commande, l'agrégat et la policy qui l'entourent (niveau processus).

Une policy, au sens de l'Event Storming, est une réaction « quand cet événement arrive, lancer cette commande ». Son nom suit la forme `When<Event><Action>`. Le mot `Policy` seul reste réservé aux règles d'un tenant (voir le [glossaire](../glossary.md)).

## Lire les diagrammes

Une modélisation en post-it ne se traduit pas fidèlement en Mermaid. Chaque post-it devient une boîte colorée, chaque lien de causalité une flèche. Un même agrégat apparaît plusieurs fois s'il reçoit plusieurs commandes, comme sur un mur de post-it.

| Couleur | Post-it | Exemple |
| --- | --- | --- |
| Orange | Événement, fait au passé | `qualification.decided` |
| Bleu | Commande | `QualifyTicket` |
| Lilas | Policy | `WhenTicketIsReceivedQualifyTicket` |
| Jaune pâle | Agrégat | `Ticket` |
| Jaune vif, bords arrondis | Acteur | Agent support |
| Rose | Système externe au contexte | `decision-gateway`, ERP |
| Vert | Read model | File des brouillons à valider |

Un cadre gris regroupe les post-it d'un même bounded context. Un événement marqué « interne » est un événement de domaine, non publié.

## Chronologie

Un ticket est reçu, qualifié, puis suit l'un des trois chemins décidés par la politique du tenant : réponse automatique, brouillon à valider, ou escalade. Le watchdog et la détection d'incident se greffent sur ces chemins.

1. `ticket.received` : un client a soumis un ticket ; `ticketing` l'a masqué et enregistré.
2. `qualification.decided` : le modèle a répondu aux questions, la politique a pris la décision de tri.
3. Qualification enregistrée (interne) : le ticket passe à `QUALIFIED`, ou directement à `ESCALATED` si la décision de tri est `escalate`.
4. `reply.drafted` : `responder` a rédigé un brouillon (`auto_reply` ou `draft_for_review`).
5. Brouillon soumis à validation (interne), ou réponse approuvée directement en `auto_reply`.
6. Brouillon refusé : `review.rejected` demande un second brouillon ; un deuxième refus escalade le ticket.
7. Réponse approuvée (interne), puis réponse envoyée (interne) : le ticket passe à `RESPONDED`.
8. Échéance dépassée : le watchdog escalade le ticket, quel que soit l'état non final où il est bloqué.
9. `incident.detected` : un groupe de tickets similaires a franchi le seuil ; `ticketing` y rattache les tickets.

### Réception et qualification (J1)

Le chemin livré par J1, de la soumission à l'enregistrement de la qualification :

```mermaid
flowchart LR
    subgraph ticketing_reception["ticketing"]
        customer(["Client du site<br/>[Acteur]"])
        receive_ticket["ReceiveTicket<br/>[Commande]"]
        received_ticket["Ticket<br/>[Agrégat]"]
        ticket_received["ticket.received<br/>[Événement]"]
    end

    subgraph qualification_context["qualification"]
        qualify_policy["WhenTicketIsReceivedQualifyTicket<br/>[Policy]"]
        qualify_ticket["QualifyTicket<br/>[Commande]"]
        qualification["Qualification<br/>[Agrégat]"]
        qualification_decided["qualification.decided<br/>[Événement]"]
    end

    model["Modèle, simulé en J1<br/>[Système externe]"]

    subgraph ticketing_lifecycle["ticketing"]
        record_policy["WhenQualificationIsDecidedRecordQualification<br/>[Policy]"]
        record_qualification["RecordQualification<br/>[Commande]"]
        qualified_ticket["Ticket<br/>[Agrégat]"]
        ticket_qualified["TicketQualified ou TicketEscalated<br/>[Événement interne]"]
    end

    customer -->|"lance"| receive_ticket
    receive_ticket -->|"modifie"| received_ticket
    received_ticket -->|"produit"| ticket_received
    ticket_received -->|"déclenche"| qualify_policy
    qualify_policy -->|"lance"| qualify_ticket
    qualify_ticket -->|"modifie"| qualification
    qualification -->|"interroge"| model
    qualification -->|"produit"| qualification_decided
    qualification_decided -->|"déclenche"| record_policy
    record_policy -->|"lance"| record_qualification
    record_qualification -->|"modifie"| qualified_ticket
    qualified_ticket -->|"produit"| ticket_qualified

    classDef event fill:#ffb74d,stroke:#e65100,color:#000
    classDef command fill:#90caf9,stroke:#0d47a1,color:#000
    classDef policy fill:#ce93d8,stroke:#4a148c,color:#000
    classDef aggregate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef actor fill:#ffee58,stroke:#f57f17,color:#000
    classDef external fill:#f8bbd0,stroke:#880e4f,color:#000
    class ticket_received,qualification_decided,ticket_qualified event
    class receive_ticket,qualify_ticket,record_qualification command
    class qualify_policy,record_policy policy
    class received_ticket,qualification,qualified_ticket aggregate
    class customer actor
    class model external
    classDef bounded_context fill:#f5f5f5,stroke:#9e9e9e,color:#000
    class ticketing_reception,qualification_context,ticketing_lifecycle bounded_context
```

Lecture : le client lance la réception ; chaque événement publié déclenche une policy dans le contexte suivant, jusqu'au retour dans `ticketing`. Le diagramme compte 12 relations. Légende : voir [Lire les diagrammes](#lire-les-diagrammes).

### Rédaction d'un brouillon (J4)

Le chemin des décisions de tri `auto_reply` et `draft_for_review`, jusqu'à la décision de `ticketing` :

```mermaid
flowchart LR
    qualification_decided["qualification.decided<br/>[Événement]"]
    review_rejected["review.rejected<br/>[Événement]"]

    subgraph reply_context["reply"]
        draft_policy["WhenQualificationIsDecidedDraftReply<br/>[Policy]"]
        redraft_policy["WhenReviewIsRejectedRedraftReply<br/>[Policy]"]
        draft_reply["DraftReply<br/>[Commande]"]
        reply["Reply<br/>[Agrégat]"]
        reply_drafted["reply.drafted<br/>[Événement]"]
    end

    reply_sources["decision-gateway et ERP<br/>[Système externe]"]

    subgraph ticketing_context["ticketing"]
        record_draft_policy["WhenReplyIsDraftedRecordDraft<br/>[Policy]"]
        record_draft["RecordDraft<br/>[Commande]"]
        ticket["Ticket<br/>[Agrégat]"]
        reply_approved["ReplyApproved<br/>[Événement interne]"]
        draft_submitted["DraftSubmittedForReview<br/>[Événement interne]"]
    end

    qualification_decided -->|"déclenche"| draft_policy
    draft_policy -->|"lance"| draft_reply
    review_rejected -->|"déclenche"| redraft_policy
    redraft_policy -->|"lance"| draft_reply
    draft_reply -->|"modifie"| reply
    reply -->|"interroge"| reply_sources
    reply -->|"produit"| reply_drafted
    reply_drafted -->|"déclenche"| record_draft_policy
    record_draft_policy -->|"lance"| record_draft
    record_draft -->|"modifie"| ticket
    ticket -->|"produit, en auto_reply"| reply_approved
    ticket -->|"produit, en draft_for_review"| draft_submitted

    classDef event fill:#ffb74d,stroke:#e65100,color:#000
    classDef command fill:#90caf9,stroke:#0d47a1,color:#000
    classDef policy fill:#ce93d8,stroke:#4a148c,color:#000
    classDef aggregate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef external fill:#f8bbd0,stroke:#880e4f,color:#000
    class qualification_decided,review_rejected,reply_drafted,reply_approved,draft_submitted event
    class draft_reply,record_draft command
    class draft_policy,redraft_policy,record_draft_policy policy
    class reply,ticket aggregate
    class reply_sources external
    classDef bounded_context fill:#f5f5f5,stroke:#9e9e9e,color:#000
    class reply_context,ticketing_context bounded_context
```

Lecture : `reply` rédige un premier brouillon après la qualification, et un second après un refus ; `ticketing` approuve directement en `auto_reply` ou soumet le brouillon à un agent. Le diagramme compte 12 relations. Légende : voir [Lire les diagrammes](#lire-les-diagrammes).

### Validation et envoi (J4)

Le chemin d'un brouillon soumis à un agent, jusqu'à l'envoi de la réponse :

```mermaid
flowchart LR
    draft_submitted["DraftSubmittedForReview<br/>[Événement interne]"]

    subgraph ticketing_context["ticketing"]
        review_queue["File des brouillons à valider<br/>[Read model]"]
        agent(["Agent support<br/>[Acteur]"])
        approve_draft["ApproveDraft<br/>[Commande]"]
        reject_draft["RejectDraft<br/>[Commande]"]
        approved_ticket["Ticket<br/>[Agrégat]"]
        rejected_ticket["Ticket<br/>[Agrégat]"]
        reply_approved["ReplyApproved<br/>[Événement interne]"]
        review_rejected["review.rejected<br/>[Événement]"]
        ticket_escalated["TicketEscalated<br/>[Événement interne]"]
        send_policy["WhenReplyIsApprovedSendReply<br/>[Policy]"]
        send_reply["SendReply<br/>[Commande]"]
        sent_ticket["Ticket<br/>[Agrégat]"]
        ticket_responded["TicketResponded<br/>[Événement interne]"]
    end

    mail["Serveur de messagerie<br/>[Système externe]"]

    draft_submitted -->|"alimente"| review_queue
    review_queue -->|"informe"| agent
    agent -->|"lance"| approve_draft
    agent -->|"lance"| reject_draft
    approve_draft -->|"modifie"| approved_ticket
    reject_draft -->|"modifie"| rejected_ticket
    approved_ticket -->|"produit"| reply_approved
    rejected_ticket -->|"produit, au premier refus"| review_rejected
    rejected_ticket -->|"produit, au deuxième refus"| ticket_escalated
    reply_approved -->|"déclenche"| send_policy
    send_policy -->|"lance"| send_reply
    send_reply -->|"modifie"| sent_ticket
    sent_ticket -->|"produit"| ticket_responded
    send_reply -->|"envoie la réponse, SMTP"| mail

    classDef event fill:#ffb74d,stroke:#e65100,color:#000
    classDef command fill:#90caf9,stroke:#0d47a1,color:#000
    classDef policy fill:#ce93d8,stroke:#4a148c,color:#000
    classDef aggregate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef actor fill:#ffee58,stroke:#f57f17,color:#000
    classDef external fill:#f8bbd0,stroke:#880e4f,color:#000
    classDef read_model fill:#a5d6a7,stroke:#1b5e20,color:#000
    class draft_submitted,reply_approved,review_rejected,ticket_escalated,ticket_responded event
    class approve_draft,reject_draft,send_reply command
    class send_policy policy
    class approved_ticket,rejected_ticket,sent_ticket aggregate
    class agent actor
    class mail external
    class review_queue read_model
    classDef bounded_context fill:#f5f5f5,stroke:#9e9e9e,color:#000
    class ticketing_context bounded_context
```

Lecture : l'agent valide ou refuse depuis la file des brouillons ; une réponse approuvée, quelle que soit son origine, part par la même policy d'envoi. Le diagramme compte 14 relations. Légende : voir [Lire les diagrammes](#lire-les-diagrammes).

### Escalade et échec définitif (J2 et J4)

Le chemin d'un ticket escaladé, par la politique, par un deuxième refus ou par le watchdog :

```mermaid
flowchart LR
    subgraph ticketing_context["ticketing"]
        direction LR
        deadline_missed["Échéance dépassée<br/>[Événement interne]"]
        deadline_policy["WhenDeadlineIsMissedEscalateTicket<br/>[Policy]"]
        escalate_ticket["EscalateTicket<br/>[Commande]"]
        stuck_ticket["Ticket<br/>[Agrégat]"]
        ticket_escalated["TicketEscalated<br/>[Événement interne]"]
        priority_queue["File prioritaire des escalades<br/>[Read model]"]
        agent(["Agent support<br/>[Acteur]"])
        answer_ticket["AnswerTicket<br/>[Commande]"]
        answered_ticket["Ticket<br/>[Agrégat]"]
        reply_approved["ReplyApproved<br/>[Événement interne]"]
    end

    deadline_missed -->|"déclenche"| deadline_policy
    deadline_policy -->|"lance"| escalate_ticket
    escalate_ticket -->|"modifie"| stuck_ticket
    stuck_ticket -->|"produit"| ticket_escalated
    ticket_escalated -->|"alimente"| priority_queue
    priority_queue -->|"informe"| agent
    agent -->|"lance"| answer_ticket
    answer_ticket -->|"modifie"| answered_ticket
    answered_ticket -->|"produit"| reply_approved

    classDef event fill:#ffb74d,stroke:#e65100,color:#000
    classDef command fill:#90caf9,stroke:#0d47a1,color:#000
    classDef policy fill:#ce93d8,stroke:#4a148c,color:#000
    classDef aggregate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef actor fill:#ffee58,stroke:#f57f17,color:#000
    classDef read_model fill:#a5d6a7,stroke:#1b5e20,color:#000
    class deadline_missed,ticket_escalated,reply_approved event
    class escalate_ticket,answer_ticket command
    class deadline_policy policy
    class stuck_ticket,answered_ticket aggregate
    class agent actor
    class priority_queue read_model
    classDef bounded_context fill:#f5f5f5,stroke:#9e9e9e,color:#000
    class ticketing_context bounded_context
```

Lecture : toute escalade alimente la file prioritaire ; la réponse de l'agent rejoint ensuite le chemin d'envoi de la section précédente. Le diagramme compte 9 relations. Légende : voir [Lire les diagrammes](#lire-les-diagrammes).

`TicketEscalated` a trois origines : la décision de tri `escalate` à l'enregistrement de la qualification, le deuxième refus d'un brouillon, et l'échéance dépassée montrée ici.

### Détection d'incident (J6)

Le chemin d'un ticket qualifié jusqu'à son rattachement à un incident :

```mermaid
flowchart LR
    qualification_decided["qualification.decided<br/>[Événement]"]

    subgraph incident_context["incident"]
        cluster_policy["WhenQualificationIsDecidedClusterTicket<br/>[Policy]"]
        cluster_ticket["ClusterTicket<br/>[Commande]"]
        incident["Incident<br/>[Agrégat]"]
        incident_detected["incident.detected<br/>[Événement]"]
    end

    gateway["decision-gateway, endpoint d'embedding<br/>[Système externe]"]

    subgraph ticketing_context["ticketing"]
        attach_policy["WhenIncidentIsDetectedAttachTickets<br/>[Policy]"]
        attach_ticket["AttachTicketToIncident<br/>[Commande]"]
        ticket["Ticket<br/>[Agrégat]"]
        ticket_attached["TicketAttachedToIncident<br/>[Événement interne]"]
        ongoing_incidents["Incidents en cours<br/>[Read model]"]
    end

    qualification_decided -->|"déclenche"| cluster_policy
    cluster_policy -->|"lance"| cluster_ticket
    cluster_ticket -->|"modifie"| incident
    incident -->|"demande l'embedding"| gateway
    incident -->|"produit, au-dessus du seuil"| incident_detected
    incident_detected -->|"déclenche"| attach_policy
    attach_policy -->|"lance, une fois par ticket"| attach_ticket
    attach_ticket -->|"modifie"| ticket
    ticket -->|"produit"| ticket_attached
    ticket_attached -->|"alimente"| ongoing_incidents

    classDef event fill:#ffb74d,stroke:#e65100,color:#000
    classDef command fill:#90caf9,stroke:#0d47a1,color:#000
    classDef policy fill:#ce93d8,stroke:#4a148c,color:#000
    classDef aggregate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef external fill:#f8bbd0,stroke:#880e4f,color:#000
    classDef read_model fill:#a5d6a7,stroke:#1b5e20,color:#000
    class qualification_decided,incident_detected,ticket_attached event
    class cluster_ticket,attach_ticket command
    class cluster_policy,attach_policy policy
    class incident,ticket aggregate
    class gateway external
    class ongoing_incidents read_model
    classDef bounded_context fill:#f5f5f5,stroke:#9e9e9e,color:#000
    class incident_context,ticketing_context bounded_context
```

Lecture : chaque ticket qualifié est placé dans un groupe à partir de son embedding ; un groupe au-dessus du seuil devient un incident, et `ticketing` rattache chacun de ses tickets. Le diagramme compte 10 relations. Légende : voir [Lire les diagrammes](#lire-les-diagrammes).

## Niveau processus

### Commandes, agrégats et invariants

Chaque commande modifie un seul agrégat, dans une seule transaction.

| Commande | Lancée par | Agrégat | Invariants vérifiés | Produit | Jalon |
| --- | --- | --- | --- | --- | --- |
| `ReceiveTicket` | Client | `Ticket` | Tenant authentifié par sa clé d'API ; clé d'idempotence unique par tenant (un doublon renvoie l'identifiant existant, sans événement) | `ticket.received` | J1 |
| `QualifyTicket` | `WhenTicketIsReceivedQualifyTicket` | `Qualification` | Une qualification par ticket ; immuable une fois décidée ; liée à la version active de la politique | `qualification.decided` | J1 |
| `RecordQualification` | `WhenQualificationIsDecidedRecordQualification` | `Ticket` | Ticket en `RECEIVED` : une qualification arrivée après un changement d'état est gardée sans changer le statut (ADR 0021) et renvoie une issue nommée, retard ou doublon (ADR 0022) ; la version protège des écritures concurrentes | `TicketQualified` ou `TicketEscalated`, aucun sur un retard ou un doublon | J1 |
| `EscalateTicket` | `WhenDeadlineIsMissedEscalateTicket` | `Ticket` | Ticket dans un état non final ; échéance de l'état dépassée | `TicketEscalated` | J2 |
| `DraftReply` | `WhenQualificationIsDecidedDraftReply`, `WhenReviewIsRejectedRedraftReply` | `Reply` | Deux brouillons au plus par ticket ; un second brouillon seulement après un refus ; un remboursement au-dessus du plafond n'apparaît que dans un brouillon à valider (J6) | `reply.drafted` | J4 |
| `RecordDraft` | `WhenReplyIsDraftedRecordDraft` | `Ticket` | Ticket en `QUALIFIED` ou `DRAFT_REJECTED` | `ReplyApproved` en `auto_reply`, sinon `DraftSubmittedForReview` | J4 |
| `ApproveDraft` | Agent | `Ticket` | Ticket en `AWAITING_REVIEW` ; agent du même tenant ; une seule validation par brouillon | `ReplyApproved` | J4 |
| `RejectDraft` | Agent | `Ticket` | Mêmes invariants que `ApproveDraft` ; motif obligatoire ; au deuxième refus, le ticket est escaladé | `review.rejected` ou `TicketEscalated` | J4 |
| `AnswerTicket` | Agent | `Ticket` | Ticket en `ESCALATED` ; agent du même tenant | `ReplyApproved` | J4 |
| `SendReply` | `WhenReplyIsApprovedSendReply` | `Ticket` | Ticket en `REPLY_APPROVED` ; une seule réponse finale ; envoi protégé par une clé d'idempotence | `TicketResponded` | J4 |
| `CorrectQualification` | Agent | Aucun : correction enregistrée en ajout seul | Agent du même tenant | `feedback.recorded` | J4 |
| `ClusterTicket` | `WhenQualificationIsDecidedClusterTicket` | `Incident` | Un ticket ne rejoint qu'un incident ouvert dans sa fenêtre ; groupes cloisonnés par tenant | `incident.detected` | J6 |
| `AttachTicketToIncident` | `WhenIncidentIsDetectedAttachTickets` | `Ticket` | Un seul incident par ticket | `TicketAttachedToIncident` | J6 |

La validation d'un brouillon n'est plus un agrégat `Review` séparé : c'est une entité de `Ticket` ([ADR 0018](../adr/0018-review-inside-ticket.md)). Une validation modifie le ticket ; avec deux agrégats, la même commande aurait touché deux agrégats dans une seule transaction.

`ApproveDraft` et `AnswerTicket` s'exécutent dans `backoffice-api`, alors que `SendReply` tourne dans `ticketing-worker`. `ReplyApproved` passe donc par l'outbox de `ticketing`, sur la clé de routage privée `ticketing.internal.reply_approved` : il reste interne au contexte, mais profite des retries et de la DLQ.

### Read models

| Read model | Acteur | Décision qu'il permet | Déployable | Jalon |
| --- | --- | --- | --- | --- |
| File des brouillons à valider | Agent support | Valider ou refuser un brouillon | `backoffice-api` | J4 |
| File prioritaire des escalades | Agent support | Répondre lui-même au ticket | `backoffice-api` | J4 |
| Messages en DLQ | Administrateur | Rejouer ou purger un message | `backoffice-api` | J2 |
| Incidents en cours | Agent support | Traiter ensemble les tickets d'un incident | `backoffice-api` | J6 |

La machine à états du ticket qui découle de ces commandes est dans le [flux événementiel](event-flow.md#cycle-de-vie-du-ticket).

## Frontières des contextes

La chronologie confirme les cinq bounded contexts : chaque événement a un producteur naturel, et aucun flux ne traverse un contexte sans s'y arrêter. Deux responsabilités changent de contexte.

- Le masquage passe de `qualification` à `ticketing`, qui garde seul le texte original ([ADR 0012](../adr/0012-redact-personal-data-at-reception.md)).
- L'envoi des réponses passe de `reply` à `ticketing`, qui possède le client et le canal ([ADR 0013](../adr/0013-ticketing-delivers-replies.md)). `reply` se limite à la rédaction et, en J6, à l'agent ERP.

## Hot spots

| N° | Hot spot | Résolution |
| --- | --- | --- |
| HS-1 | Qui masque le texte et comment les autres contextes le lisent | `ticketing` masque ; le texte masqué voyage dans les événements ([ADR 0012](../adr/0012-redact-personal-data-at-reception.md)) |
| HS-2 | Qui livre la réponse au client | `ticketing` ([ADR 0013](../adr/0013-ticketing-delivers-replies.md)) |
| HS-3 | Sens d'un brouillon refusé | Nouvelle rédaction avec le motif ; escalade au deuxième refus |
| HS-4 | Clôture d'une escalade | L'agent répond dans `backoffice-api`, `ticketing` envoie |
| HS-5 | Échec définitif | Watchdog unique dans `ticketing` ([ADR 0015](../adr/0015-watchdog-for-stuck-tickets.md)) |
| HS-6 | Noms d'événements | `<agrégat producteur>.<fait au passé>` ([ADR 0014](../adr/0014-integration-event-naming.md)) |
| HS-7 | Embeddings et réaction de `ticketing` aux incidents | Embeddings par `decision-gateway` ([ADR 0016](../adr/0016-embeddings-through-gateway.md)) ; rattachement des tickets, sans ticket parent |
| HS-8 | Événements sans consommateur | `feedback.recorded` gardé pour la calibration ; `llm.call.recorded` retiré |
| HS-9 | Validation suivie dans deux contextes | Résolu par HS-2 et HS-12 : seul `ticketing` suit la validation |
| HS-10 | Fin du pipeline de J1 | `ticketing` enregistre la qualification ; J1 inclut `ticketing-worker` ([ADR 0017](../adr/0017-ticketing-worker.md)) |
| HS-11 | Étapes de la gateway incohérentes | Les étapes de `DecisionRequest` sont `classify`, `safety`, `draft` et `agent_erp` ; l'étape `incident` passe par l'endpoint d'embedding |
| HS-12 | `ApproveDraft` modifiait deux agrégats | La validation devient une entité de `Ticket` ([ADR 0018](../adr/0018-review-inside-ticket.md)) |
| HS-13 | Une réponse approuvée dans `backoffice-api` doit être envoyée par `ticketing-worker` | `ReplyApproved` par l'outbox, sur une clé de routage privée |

Restent ouverts, à trancher en J6 :

- l'ajout d'un ticket à un incident déjà détecté, et la fermeture d'un incident ;
- la publication de la validation d'un brouillon, si `reply` doit exécuter un remboursement validé par un agent.

*Dernière revue : 2026-12-06*
