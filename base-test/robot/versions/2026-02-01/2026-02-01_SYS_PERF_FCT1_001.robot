*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT1_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT1_REQ_015, SSS_FCT1_REQ_078, SSS_FCT1_REQ_025, SSS_FCT1_REQ_042
${exigences_cas_3}    SSS_FCT1_REQ_055, SSS_FCT1_REQ_089, SSS_FCT1_REQ_099, SSS_FCT1_REQ_057
${exigences_cas_4}    SSS_FCT1_REQ_036

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT1_REQ_057 SSS_FCT1_REQ_105 SSS_FCT1_REQ_045 SSS_FCT1_REQ_012 SSS_FCT1_REQ_089
    Rejouer la séquence opérateur

Lancer le scénario nominal 2
    Documentation    @requirements: ${exigences_cas_2}
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_3} SSS_FCT1_REQ_015
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux

Couper puis rétablir la liaison 4
    Documentation    @requirements: ${exigences_cas_4} SSS_FCT1_REQ_035 SSS_FCT1_REQ_042
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
