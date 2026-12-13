*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT2_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_FCT3_REQ_008, SSS_FCT3_REQ_012
${base_cas_4}    SSS_FCT3_REQ_012
${exigences_cas_4}    ${base_cas_4}

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @requirements: SSS_FCT3_REQ_055
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 2
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT2_REQ_059
    ...    @writingStatus: relu
    Contrôler les journaux

Vérifier l'affichage de l'IHM 3
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_3}
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 4
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 5
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT3_REQ_118 SSS_FCT3_REQ_008
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
