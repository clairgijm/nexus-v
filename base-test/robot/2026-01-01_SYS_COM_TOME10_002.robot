*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME10_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${base_cas_4}    SSS_TOME10_REQ_102
${exigences_cas_4}    ${base_cas_4}

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @requirements: SSS_TOME10_REQ_024 SSS_TOME10_REQ_013 SSS_TOME10_REQ_039 SSS_TOME10_REQ_056 SSS_TOME10_REQ_078
    Contrôler les journaux

Provoquer le cas dégradé 2
    Documentation    @requirements: SSS_TOME10_REQ_078 SSS_TOME10_REQ_029 SSS_TOME10_REQ_022
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 3
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME10_REQ_094 SSS_TOME10_REQ_037
    ...    @writingStatus: en cours
    Contrôler les journaux    ${DELAI}

Contrôler les journaux 4
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_4} SSS_TOME10_REQ_056 SSS_TOME10_REQ_013
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
