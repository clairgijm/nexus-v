*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME6_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME6_REQ_040
${exigences_cas_5}    SSS_TOME6_REQ_091
${exigences_cas_12}    SSS_TOME6_REQ_138
${exigences_cas_13}    SSS_TOME6_REQ_037
${exigences_cas_15}    SSS_TOME6_REQ_062

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_1} SSS_TOME6_REQ_110
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 2
    Documentation    @requirements: SSS_TOME6_REQ_028 SSS_TOME6_REQ_091
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 3
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME6_REQ_069
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_TOME6_REQ_084
    Provoquer le cas dégradé
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 5
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_5}
    Rejouer la séquence opérateur

Contrôler les journaux 6
    Documentation    @requirements: SSS_TOME6_REQ_099
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 7
    Documentation    @requirements: SSS_TOME6_REQ_110 SSS_TOME6_REQ_030
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 8
    Documentation    @requirements: SSS_TOME6_REQ_115
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 9
    Documentation    @requirements: SSS_TOME6_REQ_014
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 10
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME6_REQ_061
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 11
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_036 SSS_TOME6_REQ_115
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 12
    Documentation    @requirements: ${exigences_cas_12}
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 13
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_13}
    Rejouer la séquence opérateur    ${DELAI}
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 14
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME6_REQ_086
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 15
    Documentation    @requirements: ${exigences_cas_15}
    Lancer le scénario nominal

Couper puis rétablir la liaison 16
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME6_REQ_030 SSS_TOME6_REQ_014
    ...    @writingStatus: relu
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 17
    Documentation    @author: P. Durand
    ...    @requirements: SSS_TOME6_REQ_047
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
