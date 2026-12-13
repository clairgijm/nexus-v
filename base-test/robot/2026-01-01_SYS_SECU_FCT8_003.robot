*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT8_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_3}    SSS_FCT8_REQ_071, SSS_FCT8_REQ_024, SSS_FCT8_REQ_009, SSS_FCT8_REQ_047

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT8_REQ_074 SSS_FCT8_REQ_051 SSS_FCT8_REQ_056 SSS_FCT8_REQ_089 SSS_FCT8_REQ_009
    ...    @writingStatus: validé
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Provoquer le cas dégradé 2
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT8_REQ_110 SSS_FCT8_REQ_026 SSS_FCT8_REQ_047 SSS_FCT8_REQ_013
    ...    @writingStatus: relu
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_3} SSS_FCT8_REQ_110
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
