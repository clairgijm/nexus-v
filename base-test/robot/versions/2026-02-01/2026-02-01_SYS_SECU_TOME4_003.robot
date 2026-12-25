*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME4_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME4_REQ_097
${exigences_cas_6}    SSS_TOME4_REQ_105
${exigences_cas_9}    SSS_TOME4_REQ_083

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: ${exigences_cas_1}
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Rejouer la séquence opérateur 2
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME4_REQ_131
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 3
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME4_REQ_120 SSS_TOME4_REQ_027
    ...    @writingStatus: validé
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 4
    Documentation    @requirements: SSS_TOME4_REQ_002
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: SSS_TOME4_REQ_078 SSS_TOME4_REQ_018
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 6
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_6}
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Provoquer le cas dégradé 7
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME4_REQ_055
    Rejouer la séquence opérateur

Provoquer le cas dégradé 8
    Documentation    @requirements: SSS_TOME4_REQ_023 SSS_TOME4_REQ_131
    ...    @author: M. Moreau
    ...    @writingStatus: brouillon
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 9
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_9}
    ...    @writingStatus: relu
    Contrôler les journaux

Lancer le scénario nominal 10
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME4_REQ_024
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    ${DELAI}

Lancer le scénario nominal 11
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME4_REQ_018 SSS_TOME4_REQ_083
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Provoquer le cas dégradé 12
    Documentation    @requirements: SSS_TOME4_REQ_027
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
