*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME6_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME6_REQ_118
${exigences_cas_5}    SSS_TOME6_REQ_070
${exigences_cas_11}    SSS_TOME6_REQ_002

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @requirements: SSS_TOME6_REQ_093
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: ${exigences_cas_2}
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    Provoquer le cas dégradé
    Contrôler les journaux

Lancer le scénario nominal 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME6_REQ_027 SSS_TOME6_REQ_002
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 4
    Documentation    @requirements: SSS_TOME6_REQ_097
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 5
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_5} SSS_TOME6_REQ_027
    ...    @writingStatus: validé
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

Vérifier l'affichage de l'IHM 6
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME6_REQ_006
    ...    @writingStatus: en cours
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 7
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_098
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 8
    Documentation    @requirements: SSS_TOME6_REQ_100 SSS_TOME6_REQ_098
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Provoquer le cas dégradé    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 9
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_TOME6_REQ_013
    Contrôler les journaux
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 10
    Documentation    @requirements: SSS_TOME6_REQ_138 SSS_TOME6_REQ_060
    ...    @author: P. Durand
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 11
    Documentation    @requirements: ${exigences_cas_11}
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    ${DELAI}

Vérifier l'affichage de l'IHM 12
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @comment: cas limite
    ...    @requirements: SSS_TOME6_REQ_060
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
