*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT3_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_FCT3_REQ_072, SSS_FCT3_REQ_075, SSS_FCT3_REQ_076, SSS_FCT3_REQ_018, SSS_FCT3_REQ_133, SSS_FCT3_REQ_069
${exigences_cas_4}    SSS_FCT3_REQ_133, SSS_FCT3_REQ_118, SSS_FCT3_REQ_090, SSS_FCT3_REQ_145
${exigences_cas_5}    SSS_FCT3_REQ_129, SSS_FCT3_REQ_001

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: SSS_FCT3_REQ_123 SSS_FCT3_REQ_024 SSS_FCT3_REQ_065 SSS_FCT3_REQ_116
    Lancer le scénario nominal
    Contrôler les journaux
    Contrôler les journaux

Provoquer le cas dégradé 2
    Documentation    @requirements: ${exigences_cas_2}
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_FCT3_REQ_026 SSS_FCT3_REQ_034 SSS_FCT3_REQ_069 SSS_FCT3_REQ_039 SSS_FCT3_REQ_018 SSS_FCT3_REQ_072
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 4
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_4}
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 5
    Documentation    @requirements: ${exigences_cas_5} SSS_FCT3_REQ_106 SSS_FCT3_REQ_032 SSS_FCT3_REQ_034 SSS_FCT3_REQ_116
    ...    @author: J. Martin
    ...    @writingStatus: brouillon
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
