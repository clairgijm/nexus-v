*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT5_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_FCT5_REQ_016
${exigences_cas_4}    SSS_FCT5_REQ_065 SSS_FCT5_REQ_137

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_1} SSS_FCT5_REQ_060 SSS_FCT5_REQ_044 SSS_FCT5_REQ_099 SSS_FCT5_REQ_128
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Couper puis rétablir la liaison 2
    Documentation    @requirements: SSS_FCT5_REQ_037 SSS_FCT5_REQ_067 SSS_FCT5_REQ_116 SSS_FCT5_REQ_078 SSS_FCT5_REQ_099
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_FCT5_REQ_128 SSS_FCT5_REQ_022 SSS_FCT5_REQ_084 SSS_FCT5_REQ_016
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Couper puis rétablir la liaison

Lancer le scénario nominal 4
    Documentation    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_4} SSS_FCT5_REQ_019 SSS_FCT5_REQ_078
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
