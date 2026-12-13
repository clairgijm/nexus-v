*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT2_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT2_REQ_029,SSS_FCT2_REQ_082,SSS_FCT2_REQ_119,SSS_FCT2_REQ_035,SSS_FCT2_REQ_034

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT2_REQ_090 SSS_FCT2_REQ_010 SSS_FCT2_REQ_086 SSS_FCT2_REQ_013
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_FCT2_REQ_126 SSS_FCT2_REQ_111 SSS_FCT2_REQ_106 SSS_FCT2_REQ_050 SSS_FCT2_REQ_035 SSS_FCT2_REQ_013 SSS_FCT2_REQ_086
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Rejouer la séquence opérateur 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT2_REQ_051 SSS_FCT2_REQ_131 SSS_FCT2_REQ_034
    ...    @comment: dépend du simulateur
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
