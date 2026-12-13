*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT4_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_FCT4_REQ_064
${exigences_cas_4}    SSS_FCT4_REQ_030,SSS_FCT4_REQ_035
${exigences_cas_7}    SSS_FCT4_REQ_132,SSS_FCT4_REQ_064

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: ${exigences_cas_1} SSS_FCT4_REQ_047
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal

Provoquer le cas dégradé 2
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT4_REQ_046 SSS_FCT4_REQ_005 SSS_FCT4_REQ_030
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT4_REQ_044 SSS_FCT4_REQ_109
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 4
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_4}
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 5
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT4_REQ_114 SSS_FCT4_REQ_005
    ...    @writingStatus: relu
    Contrôler les journaux
    Contrôler les journaux
    Provoquer le cas dégradé

Lancer le scénario nominal 6
    Documentation    @requirements: SSS_FCT4_REQ_024
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur

Provoquer le cas dégradé 7
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_7}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
