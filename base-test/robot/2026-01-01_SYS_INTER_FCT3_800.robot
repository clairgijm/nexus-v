*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT3_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_FCT4_REQ_102
${exigences_cas_3}    SSS_FCT4_REQ_033, SSS_FCT4_REQ_102
${exigences_cas_4}    SSS_FCT4_REQ_135

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @requirements: SSS_FCT3_REQ_030
    Lancer le scénario nominal
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 2
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_2}
    ...    @comment: repris de la campagne V1
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

Couper puis rétablir la liaison 3
    Documentation    @requirements: ${exigences_cas_3}
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
