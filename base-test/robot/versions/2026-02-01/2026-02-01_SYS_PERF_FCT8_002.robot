*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT8_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_4}    SSS_FCT8_REQ_012, SSS_FCT8_REQ_095, SSS_FCT8_REQ_017
${exigences_cas_5}    SSS_FCT8_REQ_045

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_FCT8_REQ_023 SSS_FCT8_REQ_109
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Provoquer le cas dégradé
    Provoquer le cas dégradé

Lancer le scénario nominal 2
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT8_REQ_037 SSS_FCT8_REQ_019 SSS_FCT8_REQ_095 SSS_FCT8_REQ_045
    ...    @comment: cas limite
    Lancer le scénario nominal

Rejouer la séquence opérateur 3
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT8_REQ_017 SSS_FCT8_REQ_040
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 4
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_4}
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 5
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_5}
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 6
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT8_REQ_088
    ...    @writingStatus: en cours
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
