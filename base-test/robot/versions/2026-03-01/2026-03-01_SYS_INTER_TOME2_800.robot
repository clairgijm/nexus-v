*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME2_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME3_REQ_111
${exigences_cas_4}    SSS_TOME3_REQ_047

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_1}
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Lancer le scénario nominal 2
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME3_REQ_113 SSS_TOME2_REQ_054 SSS_TOME3_REQ_111
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 3
    Documentation    @requirements: SSS_TOME3_REQ_106
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 4
    Documentation    @requirements: ${exigences_cas_4}
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: SSS_TOME2_REQ_054
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
